using ChristianFitness.Application.Abstractions;
using ChristianFitness.Application.Content;

namespace ChristianFitness.Application.Tests.Content;

/// <summary>A store with nothing uploaded: it knows only the image the release carries.</summary>
internal sealed class NoImages : IImageStore
{
    public Task<bool> ExistsAsync(string key, CancellationToken cancellationToken) => Task.FromResult(key == ContentSet.FeaturedImageKey);

    public Task SaveAsync(string key, ReadOnlyMemory<byte> content, CancellationToken cancellationToken) => throw new InvalidOperationException();

    public Task<StoredImage?> OpenAsync(string key, CancellationToken cancellationToken) => throw new InvalidOperationException();

    public Task DeleteAsync(string key, CancellationToken cancellationToken) => throw new InvalidOperationException();
}
