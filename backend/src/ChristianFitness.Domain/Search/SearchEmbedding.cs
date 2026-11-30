namespace ChristianFitness.Domain.Search;

/// <summary>What a <see cref="SearchEmbedding"/> belongs to: site search finds these three by meaning (L2-091).</summary>
public enum SearchKind
{
    Story,
    Event,
    Listing,
}

/// <summary>
/// The embedding of one published item's searchable text (L2-091 AC1; ADR 0127), keyed by
/// <see cref="Kind"/> and <see cref="ItemId"/>. <see cref="TextHash"/> is the hash of the text it was
/// made from, so a changed text is seen and an unchanged one is not embedded again.
/// </summary>
public sealed class SearchEmbedding
{
    private SearchEmbedding()
    {
    }

    public SearchKind Kind { get; private set; }

    public Guid ItemId { get; private set; }

    /// <summary>The model's vector, stored as pgvector's <c>vector</c> column.</summary>
    public float[] Embedding { get; private set; } = [];

    public string TextHash { get; private set; } = string.Empty;

    public DateTimeOffset MadeAt { get; private set; }

    public static SearchEmbedding Create(SearchKind kind, Guid itemId, float[] embedding, string textHash, DateTimeOffset madeAt)
    {
        ArgumentNullException.ThrowIfNull(embedding);
        ArgumentException.ThrowIfNullOrEmpty(textHash);
        return new SearchEmbedding { Kind = kind, ItemId = itemId, Embedding = embedding, TextHash = textHash, MadeAt = madeAt };
    }
}
