using System.Collections.Concurrent;
using ChristianFitness.Application.Search;
using ChristianFitness.Domain.Search;
using ChristianFitness.Infrastructure.Persistence;
using Microsoft.EntityFrameworkCore;

namespace ChristianFitness.Api.Tests.Search;

/// <summary>
/// Azure OpenAI, faked (ADR 0127): each text a test names has the vector it gives; any other text
/// has a vector of its own made from its hash, outside the dimensions tests use, so it is close to nothing they name. It records every text it
/// was asked for, and fails every call while <see cref="Failing"/>.
/// </summary>
public sealed class FakeEmbeddings : IEmbeddings
{
    private readonly ConcurrentDictionary<string, float[]> _vectors = new(StringComparer.Ordinal);

    public ConcurrentQueue<string> Asked { get; } = new();

    public bool Failing { get; set; }

    public bool IsConfigured => true;

    public void Give(string text, params float[] vector) => _vectors[text] = vector;

    public Task<IReadOnlyList<float[]>> EmbedAsync(IReadOnlyList<string> texts, CancellationToken cancellationToken)
    {
        foreach (var text in texts)
        {
            Asked.Enqueue(text);
        }

        if (Failing)
        {
            throw new EmbeddingsUnavailableException("fake_failing");
        }

        return Task.FromResult<IReadOnlyList<float[]>>([.. texts.Select(VectorOf)]);
    }

    private float[] VectorOf(string text)
    {
        if (_vectors.TryGetValue(text, out var vector))
        {
            return vector;
        }

        var hash = (uint)StringComparer.Ordinal.GetHashCode(text);
        // Past the 12 dimensions tests rank along, so close to none of them.
        return [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1 + (hash % 97), 1 + (hash % 89)];
    }
}

/// <summary>
/// Ranks by cosine similarity in memory, as pgvector does in SQL (ADR 0127): EF Core InMemory has
/// no vector operators.
/// </summary>
internal sealed class InMemorySimilarSearch(AppDbContext db) : ISimilarSearch
{
    public async Task<IReadOnlyList<SimilarItem>> ClosestAsync(
        SearchKind kind,
        float[] query,
        IReadOnlyCollection<Guid> candidates,
        int limit,
        double floor,
        CancellationToken cancellationToken)
    {
        var rows = await db.SearchEmbeddings.AsNoTracking().Where(e => e.Kind == kind).ToListAsync(cancellationToken);
        return [.. rows
            .Where(e => candidates.Contains(e.ItemId))
            .Select(e => new SimilarItem(e.ItemId, Cosine(query, e.Embedding)))
            .Where(s => s.Similarity >= floor)
            .OrderByDescending(s => s.Similarity)
            .Take(limit)];
    }

    private static double Cosine(float[] a, float[] b)
    {
        var n = Math.Max(a.Length, b.Length);
        double dot = 0, na = 0, nb = 0;
        for (var i = 0; i < n; i++)
        {
            double x = i < a.Length ? a[i] : 0, y = i < b.Length ? b[i] : 0;
            dot += x * y;
            na += x * x;
            nb += y * y;
        }

        return na == 0 || nb == 0 ? 0 : dot / Math.Sqrt(na * nb);
    }
}
