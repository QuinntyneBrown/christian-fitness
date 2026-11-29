namespace ChristianFitness.Domain.Content;

/// <summary>
/// The record that a piece of shipped content was brought in (L2-084; ADR 0119). While it exists the
/// import leaves that piece alone for good, so what staff later edit, unpublish, cancel or remove
/// stays as they left it.
/// </summary>
public sealed class ImportedContent
{
    public const int KeyMaxLength = 120;

    private ImportedContent()
    {
    }

    /// <summary>The content's own key, such as <c>event:santa-shuffle-2026</c>.</summary>
    public string Key { get; private set; } = string.Empty;

    public DateTimeOffset ImportedAt { get; private set; }

    public static ImportedContent Of(string key, DateTimeOffset at)
    {
        ArgumentException.ThrowIfNullOrWhiteSpace(key);
        return new ImportedContent { Key = key, ImportedAt = at };
    }
}
