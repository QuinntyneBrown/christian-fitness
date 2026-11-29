using ChristianFitness.Application.Abstractions;
using ChristianFitness.Application.Content;
using ChristianFitness.Application.Seeding;
using ChristianFitness.Domain.Directory;
using ChristianFitness.Domain.Events;
using ChristianFitness.Domain.Members;
using ChristianFitness.Domain.News;
using ChristianFitness.Infrastructure.Persistence;
using Microsoft.EntityFrameworkCore;
using Microsoft.Extensions.Time.Testing;

namespace ChristianFitness.Application.Tests.Content;

/// <summary>
/// L2-084 (ADR 0119): the import adds each shipped piece once, through the staff editor's rules,
/// leaves out an invalid or started one without stopping, and never undoes what staff did.
/// </summary>
public sealed class ContentImporterTests : IDisposable
{
    private static CancellationToken Token => TestContext.Current.CancellationToken;

    private readonly FakeTimeProvider _time = new(new DateTimeOffset(2026, 11, 29, 15, 0, 0, TimeSpan.Zero));
    private readonly AppDbContext _db = new(new DbContextOptionsBuilder<AppDbContext>().UseInMemoryDatabase($"content-{Guid.NewGuid():N}").Options);

    public void Dispose() => _db.Dispose();

    private async Task<ContentImportReport> ImportAsync(ContentSet content)
    {
        await new SeedRunner([new BylineSeed(_time)], _db).RunAsync(Token);
        return await new ContentImporter(_db, _time, new NoImages()).RunAsync(content, Token);
    }

    [Fact]
    public async Task Given_an_empty_store_When_the_content_is_imported_Then_the_listing_is_published_verified_and_sourced()
    {
        var report = await ImportAsync(Sample.Set());

        Assert.Equal((5, 0), (report.Added, report.Skipped.Count));
        var listing = await _db.DirectoryListings.SingleAsync(l => l.Name == "Sample Club", Token);
        Assert.Equal(
            (ListingStatus.Published, true, "https://club.example.org/about", "https://club.example.org", (Guid?)null),
            (listing.Status, listing.IsVerified, listing.SourceUrl, listing.WebsiteUrl, listing.MemberId));
    }

    [Fact]
    public async Task Given_an_empty_store_When_the_content_is_imported_Then_the_event_is_another_organizers_published_at_its_Toronto_time()
    {
        await ImportAsync(Sample.Set());

        var e = await _db.Events.SingleAsync(Token);
        Assert.Equal(
            (EventStatus.Published, new DateTimeOffset(2026, 12, 12, 15, 0, 0, TimeSpan.Zero), ContentSet.IdOf("listing:sample-club"), "https://club.example.org/run", "https://club.example.org/sign-up", "$20"),
            (e.Status, e.StartsAt, e.HostListingId, e.SourceUrl, e.SignUpUrl, e.ExternalPrice));
    }

    [Fact]
    public async Task Given_an_empty_store_When_the_content_is_imported_Then_the_professional_has_no_account_and_their_directory_entry_links_to_it()
    {
        await ImportAsync(Sample.Set());

        var service = await _db.ServiceListings.SingleAsync(Token);
        var entry = await _db.DirectoryListings.SingleAsync(l => l.Name == "Sample Club", Token);
        Assert.Equal(
            ((Guid?)null, (Guid?)null, "https://rd.example.org/about", "https://rd.example.org", (Guid?)service.Id),
            (service.MemberId, service.ApplicationId, service.SourceUrl, service.ContactUrl, entry.ServiceListingId));
    }

    [Fact]
    public async Task Given_two_stories_When_imported_Then_both_are_published_by_CF_Team_outside_the_weekly_with_the_last_newest_and_audited_by_the_system_account()
    {
        await ImportAsync(Sample.Set());

        var stories = await _db.Stories.OrderBy(s => s.PublishedAt).ToListAsync(Token);
        Assert.Equal(["first-story", "second-story"], stories.Select(s => s.Slug));
        Assert.All(stories, s => Assert.Equal(
            (StoryStatus.Published, (Guid?)BylineSeed.TeamBylineId, false),
            (s.Status, s.BylineId, s.IncludeInWeekly)));
        var audit = await _db.AuditEntries.ToListAsync(Token);
        Assert.Equal(
            ["event.imported", "listing.imported", "service_listing.imported", "story.published", "story.published"],
            audit.Select(a => a.Action).Order(StringComparer.Ordinal));
        Assert.All(audit, a => Assert.Equal(SystemMembers.ChristianFitnessId, a.ActorMemberId));
    }

    [Fact]
    public async Task Given_imported_content_When_it_is_imported_again_Then_nothing_is_added()
    {
        await ImportAsync(Sample.Set());
        var audited = await _db.AuditEntries.CountAsync(Token);

        var again = await ImportAsync(Sample.Set());

        Assert.Equal((0, 0), (again.Added, again.Skipped.Count));
        Assert.Equal(
            (1, 1, 1, 2, audited),
            (await _db.DirectoryListings.CountAsync(Token), await _db.Events.CountAsync(Token), await _db.ServiceListings.CountAsync(Token),
             await _db.Stories.CountAsync(Token), await _db.AuditEntries.CountAsync(Token)));
    }

    [Fact]
    public async Task Given_staff_removed_cancelled_and_unpublished_imported_pieces_When_imported_again_Then_none_is_restored()
    {
        await ImportAsync(Sample.Set());
        (await _db.DirectoryListings.SingleAsync(Token)).Remove();
        (await _db.Events.SingleAsync(Token)).Cancel();
        _db.ServiceListings.Remove(await _db.ServiceListings.SingleAsync(Token));
        _db.Stories.Remove(await _db.Stories.SingleAsync(s => s.Slug == "first-story", Token));
        await _db.SaveChangesAsync(Token);

        var again = await ImportAsync(Sample.Set());

        Assert.Equal(0, again.Added);
        Assert.Equal(
            (ListingStatus.Removed, EventStatus.Cancelled, 0, 1),
            ((await _db.DirectoryListings.SingleAsync(Token)).Status, (await _db.Events.SingleAsync(Token)).Status,
             await _db.ServiceListings.CountAsync(Token), await _db.Stories.CountAsync(Token)));
    }

    [Fact]
    public async Task Given_an_event_that_has_started_When_the_content_is_imported_Then_it_is_left_out_and_the_rest_is_added()
    {
        _time.SetUtcNow(new DateTimeOffset(2026, 12, 12, 15, 0, 0, TimeSpan.Zero));

        var report = await ImportAsync(Sample.Set());

        Assert.Equal([new ContentSkip("event:sample-run", "start_in_past")], report.Skipped);
        Assert.Equal((4, 0), (report.Added, await _db.Events.CountAsync(Token)));
    }

    [Fact]
    public async Task Given_an_invalid_listing_When_the_content_is_imported_Then_it_and_its_event_are_left_out_whole_and_the_rest_is_added()
    {
        var sample = Sample.Set();
        var report = await ImportAsync(sample with { Listings = [sample.Listings[0] with { Tagline = new string('x', 101) }] });

        Assert.Equal(
            [new ContentSkip("listing:sample-club", "tagline_too_long"), new ContentSkip("event:sample-run", "host_not_listed")],
            report.Skipped);
        Assert.Equal(
            (0, 0, 1, 2, 3),
            (await _db.DirectoryListings.CountAsync(Token), await _db.Events.CountAsync(Token), await _db.ServiceListings.CountAsync(Token),
             await _db.Stories.CountAsync(Token), await _db.ImportedContent.CountAsync(Token)));
    }

    [Theory]
    [InlineData("http://club.example.org/about")]
    [InlineData("not a link")]
    [InlineData("https://user:secret@club.example.org/about")]
    public async Task Given_a_listing_whose_source_is_not_a_public_https_page_When_imported_Then_it_is_left_out(string source)
    {
        var sample = Sample.Set();

        var report = await ImportAsync(sample with { Listings = [sample.Listings[0] with { SourceUrl = source }], Events = [] });

        Assert.Equal([new ContentSkip("listing:sample-club", "source_invalid")], report.Skipped);
    }

    [Fact]
    public async Task Given_a_story_whose_text_does_not_link_its_source_When_imported_Then_it_is_left_out()
    {
        var sample = Sample.Set();

        var report = await ImportAsync(sample with { Stories = [sample.Stories[0] with { Text = "No link here." }] });

        Assert.Equal([new ContentSkip("story:first", "source_invalid")], report.Skipped);
        Assert.Empty(await _db.Stories.ToListAsync(Token));
    }

    [Fact]
    public async Task Given_a_Lead_story_already_published_When_a_shipped_Lead_is_imported_Then_it_joins_the_top_stories()
    {
        var sample = Sample.Set();
        await ImportAsync(sample with { Stories = [sample.Stories[1]] });

        await ImportAsync(sample with { Stories = [sample.Stories[1], sample.Stories[0] with { Placement = "lead" }] });

        Assert.Equal(
            [("first-story", StoryPlacement.Top), ("second-story", StoryPlacement.Lead)],
            (await _db.Stories.OrderBy(s => s.Slug).ToListAsync(Token)).Select(s => (s.Slug!, s.Placement)));
    }

    [Fact]
    public async Task Given_a_Lead_story_already_published_When_a_featured_story_is_imported_Then_it_takes_the_Lead_and_the_other_joins_the_latest()
    {
        var sample = Sample.Set();
        await ImportAsync(sample with { Stories = [sample.Stories[1]] });

        await ImportAsync(sample with { Stories = [sample.Stories[1], sample.Stories[0] with { Placement = "lead", Featured = true }] });

        var stories = await _db.Stories.OrderBy(s => s.Slug).ToListAsync(Token);
        Assert.Equal([("first-story", StoryPlacement.Lead), ("second-story", StoryPlacement.Latest)], stories.Select(s => (s.Slug!, s.Placement)));
        Assert.All(stories, s => Assert.Equal(StoryStatus.Published, s.Status));
    }

    [Fact]
    public async Task Given_staff_gave_the_Lead_up_When_the_featured_story_is_imported_again_Then_it_does_not_take_the_Lead_again()
    {
        var sample = Sample.Set();
        var content = sample with { Stories = [sample.Stories[0] with { Placement = "lead", Featured = true }] };
        await ImportAsync(content);
        (await _db.Stories.SingleAsync(Token)).GiveUpLead();
        await _db.SaveChangesAsync(Token);

        var report = await ImportAsync(content);

        Assert.Equal((0, StoryPlacement.Latest), (report.Added, (await _db.Stories.SingleAsync(Token)).Placement));
    }

    [Fact]
    public async Task Given_a_story_with_a_shipped_image_When_imported_Then_it_has_that_image_cropped_to_the_whole_of_it()
    {
        var sample = Sample.Set();

        await ImportAsync(sample with { Stories = [sample.Stories[0] with { ImageKey = ContentSet.FeaturedImageKey }] });

        var story = await _db.Stories.SingleAsync(Token);
        Assert.Equal((ContentSet.FeaturedImageKey, new StoryCrop(0, 0, 2400, 1350)), (story.ImageKey, story.ImageCrop));
    }

    [Fact]
    public async Task Given_a_featured_story_naming_an_image_the_release_does_not_carry_When_imported_Then_it_is_left_out_and_the_Lead_stays()
    {
        var sample = Sample.Set();
        await ImportAsync(sample with { Stories = [sample.Stories[1]] });

        var report = await ImportAsync(sample with
        {
            Stories = [sample.Stories[0] with { Placement = "lead", Featured = true, ImageKey = "00000000000000000000000000000000.jpg" }],
        });

        Assert.Equal([new ContentSkip("story:first", "image_invalid")], report.Skipped);
        Assert.Equal(StoryPlacement.Lead, (await _db.Stories.SingleAsync(Token)).Placement);
    }

    private static class Sample
    {
        public static ContentSet Set() => new(
            [new("sample-club", "organization", "Sample Club", "A club", "Toronto", "About the club.", ["Running"], "https://club.example.org", "https://club.example.org/about")],
            [new("sample-run", "Sample Run", "run", "2026-12-12", "10:00", "Sample Park", "Downtown, Toronto", "$20", "A run.", "sample-club", "https://club.example.org/sign-up", "https://club.example.org/run")],
            [new("sample-rd", "Sample Dietitian", "Registered Dietitian", "Nutrition", "RD", "Toronto", "See their website", "About them.", "https://rd.example.org", "https://rd.example.org/about", "sample-club")],
            [
                new("first", "nutrition", "latest", "First story", "A summary.", "Read [the page](https://source.example.org/one).", "first-story", "https://source.example.org/one"),
                new("second", "training", "lead", "Second story", "A summary.", "Read [the page](https://source.example.org/two).", "second-story", "https://source.example.org/two"),
            ]);
    }
}
