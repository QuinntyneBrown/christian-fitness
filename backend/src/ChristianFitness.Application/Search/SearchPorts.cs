using ChristianFitness.Domain.Search;

namespace ChristianFitness.Application.Search;

/// <summary>
/// Turns texts into embeddings (L2-091; ADR 0127). Infrastructure calls Azure OpenAI; tests bind a
/// fake. A failure, refusal or timeout raises <see cref="EmbeddingsUnavailableException"/>.
/// </summary>
public interface IEmbeddings
{
    /// <summary>Whether the deployment names the model; until it does, nothing is embedded or searched.</summary>
    bool IsConfigured { get; }

    /// <summary>One embedding per text, in the same order.</summary>
    Task<IReadOnlyList<float[]>> EmbedAsync(IReadOnlyList<string> texts, CancellationToken cancellationToken);
}

/// <summary>The embedding service could not answer. The message never carries the text.</summary>
public sealed class EmbeddingsUnavailableException : Exception
{
    public EmbeddingsUnavailableException()
        : base("embeddings_unavailable")
    {
    }

    public EmbeddingsUnavailableException(string message)
        : base(message)
    {
    }

    public EmbeddingsUnavailableException(string message, Exception innerException)
        : base(message, innerException)
    {
    }
}

/// <summary>One item close in meaning to the search text, and how close (cosine similarity).</summary>
public sealed record SimilarItem(Guid ItemId, double Similarity);

/// <summary>
/// Ranks the embeddings of one kind by cosine similarity to a query embedding (ADR 0127).
/// Infrastructure asks pgvector; tests rank in memory.
/// </summary>
public interface ISimilarSearch
{
    /// <summary>
    /// At most <paramref name="limit"/> of <paramref name="candidates"/> whose embedding is at least
    /// <paramref name="floor"/> similar to <paramref name="query"/>, closest first.
    /// </summary>
    Task<IReadOnlyList<SimilarItem>> ClosestAsync(
        SearchKind kind,
        float[] query,
        IReadOnlyCollection<Guid> candidates,
        int limit,
        double floor,
        CancellationToken cancellationToken);
}

/// <summary>The search settings a deployment gives (ADR 0127).</summary>
public sealed class SearchOptions
{
    public const string Section = "Search";

    /// <summary>The similarity below which an item is not a result (L2-091 AC3), until tuned on the shipped content.</summary>
    public double MinimumSimilarity { get; set; } = 0.3;
}
