using ChristianFitness.Application.Events;

namespace ChristianFitness.Application.Content;

/// <summary>
/// The images built into a release under <c>Content/Images</c>, each named by its image key
/// (L2-086; ADR 0125). They are read from the assembly, so every deployment serves them and no
/// release writes to the app's storage.
/// </summary>
public static class ShippedImages
{
    public static bool Has(string key)
    {
        using var stream = Open(key);
        return stream is not null;
    }

    /// <summary>The image, or none when the release carries none by that key. The caller disposes the stream.</summary>
    public static Stream? Open(string key) =>
        ImageKeys.IsKey(key) ? typeof(ShippedImages).Assembly.GetManifestResourceStream($"ChristianFitness.ContentImages.{key}") : null;

    /// <summary>The image's width and height in pixels, or none when the release carries none by that key.</summary>
    public static (int Width, int Height)? SizeOf(string key)
    {
        using var stream = Open(key);
        if (stream is null)
        {
            return null;
        }

        var content = new byte[stream.Length];
        stream.ReadExactly(content);
        return ImageKeys.SizeOf(content);
    }
}
