using ChristianFitness.Application.Abstractions;

namespace ChristianFitness.Application.Tests.Content;

/// <summary>No shipped piece has an image, so nothing asks the store.</summary>
internal sealed class NoImages : IImageStore
{
    public Task<bool> ExistsAsync(string key, CancellationToken cancellationToken) => Task.FromResult(false);

    public Task SaveAsync(string key, ReadOnlyMemory<byte> content, CancellationToken cancellationToken) => throw new InvalidOperationException();

    public Task<StoredImage?> OpenAsync(string key, CancellationToken cancellationToken) => throw new InvalidOperationException();

    public Task DeleteAsync(string key, CancellationToken cancellationToken) => throw new InvalidOperationException();
}
