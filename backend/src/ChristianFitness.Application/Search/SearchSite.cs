using ChristianFitness.Application.Abstractions;
using ChristianFitness.Application.Directory;
using ChristianFitness.Application.Errors;
using ChristianFitness.Application.News;
using ChristianFitness.Domain.Directory;
using ChristianFitness.Domain.Events;
using ChristianFitness.Domain.Search;
using FluentValidation;
using MediatR;
using Microsoft.EntityFrameworkCore;
using Microsoft.Extensions.Options;

namespace ChristianFitness.Application.Search;

/// <summary>A search of the site by <paramref name="Q"/> (L2-090, L2-091); blank asks for the latest stories.</summary>
public sealed record SearchSiteQuery(string? Q) : IRequest<SiteSearchDto>;

/// <summary>A story found: its link, section and headline. Nothing of a member (L2-090 AC10).</summary>
public sealed record StoryResultDto(string Slug, string? Section, string Headline);

/// <summary>An event found: its id, title and start.</summary>
public sealed record EventResultDto(Guid Id, string Title, DateTimeOffset StartsAt);

/// <summary>A listing found: its id, name and kind.</summary>
public sealed record ListingResultDto(Guid Id, string Name, string Kind);

/// <summary>What site search answers: each kind closest first, at most six, four and four.</summary>
public sealed record SiteSearchDto(
    IReadOnlyList<StoryResultDto> Stories,
    IReadOnlyList<EventResultDto> Events,
    IReadOnlyList<ListingResultDto> Listings);

/// <summary>The rules of site search a client and its tests can name.</summary>
public static class SiteSearchRules
{
    /// <summary>The longest search text, measured after trimming (L2-090 AC11).</summary>
    public const int TextMax = 100;

    /// <summary>The field code of a search text over <see cref="TextMax"/>.</summary>
    public const string TooLong = "search_too_long";

    /// <summary>The code of a search Azure OpenAI could not embed (L2-091 AC4).</summary>
    public const string Unavailable = "search_unavailable";

    public const int LatestStories = 4;
    public const int MaxStories = 6;
    public const int MaxEvents = 4;
    public const int MaxListings = 4;
}

public sealed class SearchSiteValidator : AbstractValidator<SearchSiteQuery>
{
    public SearchSiteValidator()
    {
        RuleFor(q => q.Q)
            .Must(q => q is null || q.Trim().Length <= SiteSearchRules.TextMax)
            .WithMessage("Search with 100 characters or fewer")
            .WithErrorCode(SiteSearchRules.TooLong)
            .WithState(_ => FieldCodeOnly.State);
    }
}

internal sealed class SearchSiteHandler(IAppDbContext db, TimeProvider time, IEmbeddings embeddings, ISimilarSearch similar, IOptions<SearchOptions> options)
    : IRequestHandler<SearchSiteQuery, SiteSearchDto>
{
    public async Task<SiteSearchDto> Handle(SearchSiteQuery request, CancellationToken cancellationToken)
    {
        var now = time.GetUtcNow();
        var text = request.Q?.Trim() ?? string.Empty;
        if (text.Length == 0)
        {
            var latest = await FrontPageStories.ReadAsync(db, PublishedStories.At(db, now), 0, SiteSearchRules.LatestStories, cancellationToken).ConfigureAwait(false);
            return new SiteSearchDto([.. latest.Select(s => new StoryResultDto(s.Slug, s.Section, s.Headline))], [], []);
        }

        float[] query;
        try
        {
            query = (await embeddings.EmbedAsync([text], cancellationToken).ConfigureAwait(false))[0];
        }
        catch (EmbeddingsUnavailableException exception)
        {
            // No word matching instead (L2-091 AC4).
            throw new RefusalException(SiteSearchRules.Unavailable, RefusalKind.Unavailable, exception);
        }

        var floor = options.Value.MinimumSimilarity;
        var embedded = db.SearchEmbeddings.AsNoTracking();

        var storyIds = await PublishedStories.At(db, now)
            .Where(s => embedded.Any(e => e.Kind == SearchKind.Story && e.ItemId == s.Id))
            .Select(s => s.Id).ToListAsync(cancellationToken).ConfigureAwait(false);
        var storyHits = await similar.ClosestAsync(SearchKind.Story, query, storyIds, SiteSearchRules.MaxStories, floor, cancellationToken).ConfigureAwait(false);
        var storyFound = storyHits.Select(h => h.ItemId).ToArray();
        var storyRows = await PublishedStories.At(db, now).Where(s => storyFound.Contains(s.Id))
            .Select(s => new { s.Id, s.Slug, s.Section, s.Headline }).ToListAsync(cancellationToken).ConfigureAwait(false);

        var eventIds = await db.Events.AsNoTracking()
            .Where(e => e.Status == EventStatus.Published && e.StartsAt > now)
            .Where(e => embedded.Any(x => x.Kind == SearchKind.Event && x.ItemId == e.Id))
            .Select(e => e.Id).ToListAsync(cancellationToken).ConfigureAwait(false);
        var eventHits = await similar.ClosestAsync(SearchKind.Event, query, eventIds, SiteSearchRules.MaxEvents, floor, cancellationToken).ConfigureAwait(false);
        var eventFound = eventHits.Select(h => h.ItemId).ToArray();
        var eventRows = await db.Events.AsNoTracking().Where(e => eventFound.Contains(e.Id))
            .Select(e => new { e.Id, e.Title, e.StartsAt }).ToListAsync(cancellationToken).ConfigureAwait(false);

        var listingIds = await db.DirectoryListings.AsNoTracking()
            .Where(l => l.Status == ListingStatus.Published)
            .Where(l => embedded.Any(x => x.Kind == SearchKind.Listing && x.ItemId == l.Id))
            .Select(l => l.Id).ToListAsync(cancellationToken).ConfigureAwait(false);
        var listingHits = await similar.ClosestAsync(SearchKind.Listing, query, listingIds, SiteSearchRules.MaxListings, floor, cancellationToken).ConfigureAwait(false);
        var listingFound = listingHits.Select(h => h.ItemId).ToArray();
        var listingRows = await db.DirectoryListings.AsNoTracking().Where(l => listingFound.Contains(l.Id))
            .Select(l => new { l.Id, l.Name, l.Kind }).ToListAsync(cancellationToken).ConfigureAwait(false);

        // Closest first: the order the ranking gave.
        return new SiteSearchDto(
            [.. storyHits.Select(h => storyRows.Single(r => r.Id == h.ItemId)).Select(r => new StoryResultDto(r.Slug!, StoryNames.Of(r.Section), r.Headline))],
            [.. eventHits.Select(h => eventRows.Single(r => r.Id == h.ItemId)).Select(r => new EventResultDto(r.Id, r.Title, r.StartsAt))],
            [.. listingHits.Select(h => listingRows.Single(r => r.Id == h.ItemId)).Select(r => new ListingResultDto(r.Id, r.Name, ListingKinds.SlugOf(r.Kind)))]);
    }
}
