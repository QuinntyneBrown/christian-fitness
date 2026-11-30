using System.Net.Http.Json;
using System.Text;
using System.Text.Json;
using System.Text.Json.Serialization;
using ChristianFitness.Application.Search;
using Microsoft.Extensions.Options;

namespace ChristianFitness.Infrastructure.Search;

/// <summary>Where the embedding model is deployed (ADR 0127). The key is a Container Apps secret.</summary>
public sealed class EmbeddingsOptions
{
    public const string Section = "Search:Embeddings";

    /// <summary>The Azure OpenAI resource, such as <c>https://name.openai.azure.com/</c>.</summary>
    public Uri? Endpoint { get; set; }

    /// <summary>The deployment of text-embedding-3-small.</summary>
    public string? Deployment { get; set; }

    public string? ApiKey { get; set; }
}

/// <summary>
/// Azure OpenAI's embeddings endpoint (L2-091; ADR 0127). Unset settings, a failure, a refusal or a
/// timeout all raise <see cref="EmbeddingsUnavailableException"/>; the text is never logged.
/// </summary>
public sealed class AzureOpenAiEmbeddings(IHttpClientFactory clients, IOptions<EmbeddingsOptions> options) : IEmbeddings
{
    public const string ClientName = "azure-openai-embeddings";

    private const string ApiVersion = "2024-10-21";

    public bool IsConfigured =>
        options.Value is { Endpoint: not null } settings && !string.IsNullOrWhiteSpace(settings.Deployment) && !string.IsNullOrWhiteSpace(settings.ApiKey);

    public async Task<IReadOnlyList<float[]>> EmbedAsync(IReadOnlyList<string> texts, CancellationToken cancellationToken)
    {
        ArgumentNullException.ThrowIfNull(texts);
        var settings = options.Value;
        if (!IsConfigured)
        {
            throw new EmbeddingsUnavailableException("embeddings_not_configured");
        }

        if (texts.Count == 0)
        {
            return [];
        }

        var address = new Uri(settings.Endpoint!, $"openai/deployments/{Uri.EscapeDataString(settings.Deployment!)}/embeddings?api-version={ApiVersion}");
        // Buffered, so the request carries its length.
        using var content = new StringContent(JsonSerializer.Serialize(new EmbeddingsRequest(texts)), Encoding.UTF8, "application/json");
        using var request = new HttpRequestMessage(HttpMethod.Post, address) { Content = content };
        request.Headers.Add("api-key", settings.ApiKey);
        try
        {
            using var response = await clients.CreateClient(ClientName).SendAsync(request, cancellationToken).ConfigureAwait(false);
            if (!response.IsSuccessStatusCode)
            {
                throw new EmbeddingsUnavailableException($"embeddings_status_{(int)response.StatusCode}");
            }

            var body = await response.Content.ReadFromJsonAsync<EmbeddingsResponse>(cancellationToken).ConfigureAwait(false);
            if (body?.Data is not { } data || data.Count != texts.Count)
            {
                throw new EmbeddingsUnavailableException("embeddings_malformed");
            }

            return [.. data.OrderBy(d => d.Index).Select(d => d.Embedding)];
        }
        catch (HttpRequestException exception)
        {
            throw new EmbeddingsUnavailableException("embeddings_unreachable", exception);
        }
        catch (TaskCanceledException exception) when (!cancellationToken.IsCancellationRequested)
        {
            throw new EmbeddingsUnavailableException("embeddings_timeout", exception);
        }
    }

    private sealed record EmbeddingsRequest([property: JsonPropertyName("input")] IReadOnlyList<string> Input);

    private sealed record EmbeddingsResponse([property: JsonPropertyName("data")] IReadOnlyList<EmbeddingData>? Data);

    private sealed record EmbeddingData(
        [property: JsonPropertyName("index")] int Index,
        [property: JsonPropertyName("embedding")] float[] Embedding);
}
