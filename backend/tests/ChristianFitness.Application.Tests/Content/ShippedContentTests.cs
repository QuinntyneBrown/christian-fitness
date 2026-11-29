using ChristianFitness.Application.Content;
using ChristianFitness.Application.Seeding;
using ChristianFitness.Domain.News;
using ChristianFitness.Infrastructure.Persistence;
using Microsoft.EntityFrameworkCore;
using Microsoft.Extensions.Time.Testing;

namespace ChristianFitness.Application.Tests.Content;

/// <summary>
/// L2-084 AC6: the content this release ships fills every part of the site, each piece has a unique
/// key and an https source, and as of the release every piece is valid, so none is left out.
/// </summary>
public sealed class ShippedContentTests : IDisposable
{
    /// <summary>The release: 29 November 2026, 18:00 in Toronto. Shipped events start after it.</summary>
    private static readonly DateTimeOffset Release = new(2026, 11, 29, 23, 0, 0, TimeSpan.Zero);

    private static CancellationToken Token => TestContext.Current.CancellationToken;

    private readonly ContentSet _content = ContentSet.Shipped();

    private readonly AppDbContext _db = new(new DbContextOptionsBuilder<AppDbContext>().UseInMemoryDatabase($"shipped-{Guid.NewGuid():N}").Options);

    public void Dispose() => _db.Dispose();

    [Fact]
    public void Given_the_shipped_content_Then_it_fills_events_the_directory_Services_and_all_six_story_sections()
    {
        Assert.NotEmpty(_content.Listings);
        Assert.NotEmpty(_content.Events);
        Assert.NotEmpty(_content.Professionals);
        Assert.Equal(
            ["community", "events", "faith-and-body", "nutrition", "pros", "training"],
            _content.Stories.Select(s => s.Section).Distinct().Order(StringComparer.Ordinal));
        Assert.Equal(1, _content.Stories.Count(s => s.Placement == "lead"));
    }

    [Fact]
    public void Given_the_shipped_content_Then_one_story_is_featured_as_the_newest_Lead_with_an_image_it_credits()
    {
        var featured = Assert.Single(_content.Stories, s => s.Featured);
        Assert.Equal((_content.Stories[^1].Key, "lead", ContentSet.FeaturedImageKey), (featured.Key, featured.Placement, featured.ImageKey));
        Assert.Contains("(https://creativecommons.org/licenses/by/2.0/)", featured.Text, StringComparison.Ordinal);
        Assert.Contains("(https://commons.wikimedia.org/wiki/File:", featured.Text, StringComparison.Ordinal);
    }

    [Fact]
    public void Given_the_shipped_content_Then_keys_slugs_and_story_sources_are_unique_and_every_source_is_https()
    {
        string[] keys =
        [
            .. _content.Listings.Select(l => $"listing:{l.Key}"),
            .. _content.Events.Select(e => $"event:{e.Key}"),
            .. _content.Professionals.Select(p => $"professional:{p.Key}"),
            .. _content.Stories.Select(s => $"story:{s.Key}"),
        ];
        Assert.Equal(keys.Length, keys.Distinct(StringComparer.Ordinal).Count());
        Assert.All(keys, key => Assert.True(key.Length <= 120, key));
        Assert.Equal(_content.Stories.Count, _content.Stories.Select(s => s.Slug).Distinct(StringComparer.Ordinal).Count());
        Assert.Equal(_content.Stories.Count, _content.Stories.Select(s => s.SourceUrl).Distinct(StringComparer.Ordinal).Count());
        string[] sources =
        [
            .. _content.Listings.Select(l => l.SourceUrl),
            .. _content.Events.SelectMany(e => new[] { e.SourceUrl, e.SignUpUrl }),
            .. _content.Professionals.SelectMany(p => new[] { p.SourceUrl, p.WebsiteUrl }),
            .. _content.Stories.Select(s => s.SourceUrl),
        ];
        Assert.All(sources, url => Assert.StartsWith("https://", url, StringComparison.Ordinal));
        Assert.All(_content.Professionals, p => Assert.True(
            p.ListingKey is null || _content.Listings.Any(l => l.Key == p.ListingKey), p.Key));
    }

    [Fact]
    public async Task Given_a_new_deployment_at_the_release_When_the_shipped_content_is_imported_Then_every_piece_is_added()
    {
        var time = new FakeTimeProvider(Release);
        await new SeedRunner([new SystemAccountSeed(time), new BylineSeed(time), new DirectoryListingSeed(DirectoryListingSeed.Team, time)], _db).RunAsync(Token);

        var report = await new ContentImporter(_db, time, new NoImages()).RunAsync(_content, Token);

        Assert.Empty(report.Skipped);
        Assert.Equal(_content.Listings.Count + _content.Events.Count + _content.Professionals.Count + _content.Stories.Count, report.Added);
        Assert.All(await _db.Stories.ToListAsync(Token), s => Assert.Equal(StoryStatus.Published, s.Status));
    }
}
