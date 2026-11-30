using System.Globalization;
using ChristianFitness.Application.Search;
using ChristianFitness.Domain.Search;
using ChristianFitness.Infrastructure.Persistence;
using Microsoft.EntityFrameworkCore;

namespace ChristianFitness.Infrastructure.Search;

/// <summary>
/// Ranks with pgvector's cosine distance operator <c>&lt;=&gt;</c> (ADR 0127). Similarity is one
/// minus the distance. The query embedding goes as a parameter cast to <c>vector</c>; nothing is
/// concatenated into the SQL.
/// </summary>
internal sealed class PgvectorSimilarSearch(AppDbContext db) : ISimilarSearch
{
    public async Task<IReadOnlyList<SimilarItem>> ClosestAsync(
        SearchKind kind,
        float[] query,
        IReadOnlyCollection<Guid> candidates,
        int limit,
        double floor,
        CancellationToken cancellationToken)
    {
        ArgumentNullException.ThrowIfNull(query);
        ArgumentNullException.ThrowIfNull(candidates);
        if (candidates.Count == 0 || limit <= 0)
        {
            return [];
        }

        var vector = "[" + string.Join(',', query.Select(v => v.ToString("R", CultureInfo.InvariantCulture))) + "]";
        var kindName = kind.ToString();
        var ids = candidates.ToArray();
        var rows = await db.Database.SqlQuery<SimilarRow>($"""
            SELECT "ItemId", 1 - ("Embedding" <=> {vector}::vector) AS "Similarity"
            FROM "SearchEmbeddings"
            WHERE "Kind" = {kindName} AND "ItemId" = ANY({ids}) AND 1 - ("Embedding" <=> {vector}::vector) >= {floor}
            ORDER BY "Embedding" <=> {vector}::vector
            LIMIT {limit}
            """).ToListAsync(cancellationToken).ConfigureAwait(false);
        return [.. rows.Select(r => new SimilarItem(r.ItemId, r.Similarity))];
    }

    private sealed record SimilarRow(Guid ItemId, double Similarity);
}
