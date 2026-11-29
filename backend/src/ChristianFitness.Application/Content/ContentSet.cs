using System.Security.Cryptography;
using System.Text;
using System.Text.Json;

namespace ChristianFitness.Application.Content;

/// <summary>A directory entry confirmed from a public page (L2-081; ADR 0122).</summary>
public sealed record ContentListing(
    string Key, string Kind, string Name, string Tagline, string Area, string Description, IReadOnlyList<string> Focus, string WebsiteUrl, string SourceUrl);

/// <summary>Another organizer's event, as its public page gives it, in Toronto time (L2-082; ADR 0120).</summary>
public sealed record ContentEvent(
    string Key, string Title, string Category, string Date, string StartTime, string Place, string Area, string? Price, string Summary,
    string HostKey, string SignUpUrl, string SourceUrl, string? SuggestionArea = null);

/// <summary>A professional as their own public page describes them (L2-083; ADR 0121).</summary>
public sealed record ContentProfessional(
    string Key, string Name, string Role, string Category, string Credentials, string Where, string Price, string About,
    string WebsiteUrl, string SourceUrl, string? ListingKey = null);

/// <summary>A CF Team story reporting one published page, which its text links to (L2-081 AC4).</summary>
public sealed record ContentStory(
    string Key, string Section, string Placement, string Headline, string Summary, string Text, string Slug, string SourceUrl,
    string? ImageKey = null, bool Featured = false);

/// <summary>
/// The content shipped with a release (L2-084; ADR 0119): every piece has a key that never changes
/// and the public page it came from. Stories are listed oldest first, so the last is the newest.
/// </summary>
public sealed record ContentSet(
    IReadOnlyList<ContentListing> Listings,
    IReadOnlyList<ContentEvent> Events,
    IReadOnlyList<ContentProfessional> Professionals,
    IReadOnlyList<ContentStory> Stories)
{
    private static readonly JsonSerializerOptions Json = new(JsonSerializerDefaults.Web);

    /// <summary>The key of the image built into this release.</summary>
    public const string FeaturedImageKey = "ed25b14bfef11468219859f1d69c0c00.jpg";

    /// <summary>The files under <c>Content/Data</c>, built into this assembly.</summary>
    public static ContentSet Shipped() => new(
        Read<ContentListing>("listings"),
        Read<ContentEvent>("events"),
        Read<ContentProfessional>("professionals"),
        Read<ContentStory>("stories"));

    /// <summary>The record id a key always makes, so a link to a piece survives a new database.</summary>
    public static Guid IdOf(string key)
    {
        var hash = SHA256.HashData(Encoding.UTF8.GetBytes($"christian-fitness-content:{key}"));
        var bytes = hash.AsSpan(0, 16).ToArray();
        bytes[7] = (byte)((bytes[7] & 0x0F) | 0x80); // version 8: a name-based id of our own making
        bytes[8] = (byte)((bytes[8] & 0x3F) | 0x80);
        return new Guid(bytes);
    }

    private static List<T> Read<T>(string name)
    {
        using var stream = typeof(ContentSet).Assembly.GetManifestResourceStream($"ChristianFitness.Content.{name}.json")
            ?? throw new InvalidOperationException($"The content file {name}.json is not built in.");
        return JsonSerializer.Deserialize<List<T>>(stream, Json) ?? [];
    }
}
