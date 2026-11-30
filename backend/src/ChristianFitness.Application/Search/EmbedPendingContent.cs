using System.Security.Cryptography;
using System.Text;
using ChristianFitness.Application.Abstractions;
using ChristianFitness.Application.News;
using ChristianFitness.Domain.Directory;
using ChristianFitness.Domain.Events;
using ChristianFitness.Domain.Search;
using MediatR;
using Microsoft.EntityFrameworkCore;

namespace ChristianFitness.Application.Search;

/// <summary>One item's searchable text and its hash (L2-091 AC1, AC7): published content only, nothing of a member.</summary>
public sealed record SearchableItem(SearchKind Kind, Guid ItemId, string Text, string Hash);

/// <summary>Builds the text each kind is embedded from (L2-091 AC1).</summary>
public static class SearchableText
{
    /// <summary>The non-blank parts, trimmed, each a paragraph.</summary>
    public static string Of(params string?[] parts) =>
        string.Join("\n\n", parts.Where(p => !string.IsNullOrWhiteSpace(p)).Select(p => p!.Trim()));

    public static SearchableItem Item(SearchKind kind, Guid id, string text) =>
        new(kind, id, text, Convert.ToHexStringLower(SHA256.HashData(Encoding.UTF8.GetBytes(text))));
}

/// <summary>
/// Embeds at most <paramref name="BatchSize"/> items anyone can see whose embedding is missing or was
/// made from other text (L2-091 AC1, AC5, AC6; ADR 0127). The publishing clock sends it each tick;
/// <c>cf embed</c> sends it until nothing is pending.
/// </summary>
public sealed record EmbedPendingContentCommand(int BatchSize = 16) : IRequest<EmbedResult>;

/// <summary>
/// How many embeddings were made, how many items are still pending, whether Azure OpenAI failed,
/// and whether the deployment names it at all.
/// </summary>
public sealed record EmbedResult(int Made, int Pending, bool Failed, bool Configured = true);

internal sealed class EmbedPendingContentHandler(SearchIndexer indexer) : IRequestHandler<EmbedPendingContentCommand, EmbedResult>
{
    public Task<EmbedResult> Handle(EmbedPendingContentCommand request, CancellationToken cancellationToken)
    {
        ArgumentNullException.ThrowIfNull(request);
        return indexer.EmbedPendingAsync(request.BatchSize, cancellationToken);
    }
}

/// <summary>
/// Embeds the pending items, one batch a call (ADR 0127): the publishing clock's job through
/// <see cref="EmbedPendingContentCommand"/>, and <c>cf embed</c>'s directly.
/// </summary>
public sealed class SearchIndexer(IAppDbContext db, TimeProvider time, IEmbeddings embeddings)
{
    public async Task<EmbedResult> EmbedPendingAsync(int batchSize, CancellationToken cancellationToken)
    {
        var now = time.GetUtcNow();
        var made = await db.SearchEmbeddings.AsNoTracking()
            .Select(e => new { e.Kind, e.ItemId, e.TextHash })
            .ToListAsync(cancellationToken).ConfigureAwait(false);
        var hashes = made.ToDictionary(e => (e.Kind, e.ItemId), e => e.TextHash);

        var stories = await PublishedStories.At(db, now)
            .Select(s => new { s.Id, s.Headline, s.Summary, s.Text })
            .ToListAsync(cancellationToken).ConfigureAwait(false);
        var events = await db.Events.AsNoTracking()
            .Where(e => e.Status == EventStatus.Published && e.StartsAt > now)
            .Select(e => new { e.Id, e.Title, e.Summary })
            .ToListAsync(cancellationToken).ConfigureAwait(false);
        var listings = await db.DirectoryListings.AsNoTracking()
            .Where(l => l.Status == ListingStatus.Published)
            .Select(l => new { l.Id, l.Name, l.Description })
            .ToListAsync(cancellationToken).ConfigureAwait(false);

        var pending = stories.Select(s => SearchableText.Item(SearchKind.Story, s.Id, SearchableText.Of(s.Headline, s.Summary, s.Text)))
            .Concat(events.Select(e => SearchableText.Item(SearchKind.Event, e.Id, SearchableText.Of(e.Title, e.Summary))))
            .Concat(listings.Select(l => SearchableText.Item(SearchKind.Listing, l.Id, SearchableText.Of(l.Name, l.Description))))
            .Where(i => !hashes.TryGetValue((i.Kind, i.ItemId), out var hash) || hash != i.Hash)
            .ToList();
        if (pending.Count == 0)
        {
            return new EmbedResult(0, 0, false);
        }

        if (!embeddings.IsConfigured)
        {
            return new EmbedResult(0, pending.Count, true, Configured: false);
        }

        var batch = pending.Take(Math.Max(1, batchSize)).ToList();
        IReadOnlyList<float[]> vectors;
        try
        {
            vectors = await embeddings.EmbedAsync([.. batch.Select(i => i.Text)], cancellationToken).ConfigureAwait(false);
        }
        catch (EmbeddingsUnavailableException)
        {
            // The items stay pending and out of the results; a later run tries again (L2-091 AC5).
            return new EmbedResult(0, pending.Count, true);
        }

        for (var i = 0; i < batch.Count; i++)
        {
            var item = batch[i];
            var row = SearchEmbedding.Create(item.Kind, item.ItemId, vectors[i], item.Hash, now);
            if (hashes.ContainsKey((item.Kind, item.ItemId)))
            {
                db.SearchEmbeddings.Update(row);
            }
            else
            {
                db.SearchEmbeddings.Add(row);
            }
        }

        await db.SaveChangesAsync(cancellationToken).ConfigureAwait(false);
        return new EmbedResult(batch.Count, pending.Count - batch.Count, false);
    }
}
