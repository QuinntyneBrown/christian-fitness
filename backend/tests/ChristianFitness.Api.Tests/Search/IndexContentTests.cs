// Acceptance Test
// Traces to: L2-091 AC1, AC5, AC7
// Description: the publishing clock embeds published stories, events and listings, again when their
// text changes, never what readers cannot see, and a failure leaves them pending.
using System.Net;
using ChristianFitness.Api.Scheduling;
using ChristianFitness.Api.Tests.Stories;
using ChristianFitness.Domain.Directory;
using ChristianFitness.Domain.News;
using ChristianFitness.Domain.Members;
using Microsoft.Extensions.DependencyInjection;
using Microsoft.Extensions.Hosting;

namespace ChristianFitness.Api.Tests.Search;

/// <summary>
/// L2-091 AC1, AC5, AC7 (ADR 0127): each tick of the publishing clock embeds the searchable text of
/// every item anyone can see whose embedding is missing or was made from other text. Saving never
/// waits for Azure OpenAI. Each test names its own words, so tests sharing the store do not meet.
/// </summary>
public sealed class IndexContentTests(IndexContentTests.Factory factory) : IClassFixture<IndexContentTests.Factory>
{
    /// <summary>The search API with the publishing clock, as Program runs it; tests tick it themselves.</summary>
    public sealed class Factory : SearchFactory
    {
        protected override void ConfigureServices(IServiceCollection services)
        {
            base.ConfigureServices(services);
            services.AddPublishingClock();
        }

        internal PublishingClock Clock => Services.GetServices<IHostedService>().OfType<PublishingClock>().Single();

        /// <summary>Ticks until nothing is left to embed, as the clock does over minutes.</summary>
        internal async Task IndexAsync()
        {
            for (var i = 0; i < 10; i++)
            {
                await Clock.TickAsync(TestContext.Current.CancellationToken);
            }
        }
    }

    private static string[] AskedSince(int before, Factory f) => [.. f.Embeddings.Asked.Skip(before)];

    [Fact]
    public async Task Given_a_published_story_event_and_listing_When_the_clock_ticks_Then_each_text_is_embedded_once_and_each_is_found()
    {
        var story = await factory.PutStoryAsync(
            "Lakeside sunrise prayer walk",
            StoryStatus.Published,
            slug: "lakeside-sunrise-prayer-walk",
            content: c => c with { Summary = "Dawn on the boardwalk.", Text = "We walked and prayed." });
        await factory.AddStoryEventAsync("Harbourfront paddle", factory.Time.GetUtcNow().AddDays(3));
        await factory.AddListingAsync(ListingKind.Organization, "Paddlers of the Bay");
        await factory.PutStoryAsync("Draft never sent", StoryStatus.Draft);
        var storyText = "Lakeside sunrise prayer walk\n\nDawn on the boardwalk.\n\nWe walked and prayed.";
        factory.Embeddings.Give(storyText, SearchFactory.Axis(4));
        factory.Embeddings.Give("Harbourfront paddle\n\nCome run with us.", SearchFactory.Axis(5));
        factory.Embeddings.Give("morning walk with God", SearchFactory.Near(4, 0.9));
        factory.Embeddings.Give("kayak outing", SearchFactory.Near(5, 0.9));
        var before = factory.Embeddings.Asked.Count;

        await factory.IndexAsync();

        var asked = AskedSince(before, factory);
        Assert.Contains(storyText, asked);
        Assert.Contains("Harbourfront paddle\n\nCome run with us.", asked);
        Assert.Contains("Paddlers of the Bay", asked);
        Assert.DoesNotContain(asked, t => t.Contains("Draft never sent", StringComparison.Ordinal));
        Assert.Equal(asked.Length, asked.Distinct().Count());
        Assert.Equal(["Lakeside sunrise prayer walk"], SearchFactory.Titles(await factory.SearchAsync("morning walk with God"), "stories", "headline"));
        Assert.Equal(["Harbourfront paddle"], SearchFactory.Titles(await factory.SearchAsync("kayak outing"), "events", "title"));
        _ = story;
    }

    [Fact]
    public async Task Given_embedded_items_When_the_clock_ticks_again_Then_nothing_is_embedded_again()
    {
        await factory.PutStoryAsync("Embedded only once", StoryStatus.Published, slug: "embedded-only-once");
        await factory.IndexAsync();
        var before = factory.Embeddings.Asked.Count;

        await factory.IndexAsync();

        Assert.Empty(AskedSince(before, factory));
    }

    [Fact]
    public async Task Given_a_published_story_whose_headline_an_Admin_changes_When_the_clock_ticks_Then_its_new_text_is_embedded()
    {
        var byline = await factory.AddBylineAsync("Index Writer");
        var story = await factory.PutStoryAsync("Before the edit", StoryStatus.Published, bylineId: byline, slug: "before-the-edit");
        await factory.IndexAsync();
        using var client = Browser.CreateClient(factory);
        var cookie = await AdminStories.SignInAsync(factory, client, "dana.index.edit@example.org", StaffRoleName.Admin);
        var body = WriteStoryTests.Fields(byline, story.Version);
        body["headline"] = "After the edit";
        body["slug"] = "before-the-edit";
        body["placement"] = "latest";
        using var saved = await AdminStories.SendAsync(client, HttpMethod.Post, $"{AdminStories.Path}/{story.Id}/update", cookie, body);
        Assert.Equal(HttpStatusCode.OK, saved.StatusCode);
        var before = factory.Embeddings.Asked.Count;

        await factory.IndexAsync();

        var asked = AskedSince(before, factory);
        Assert.Single(asked, t => t.StartsWith("After the edit", StringComparison.Ordinal));
    }

    [Fact]
    public async Task Given_Azure_OpenAI_failing_When_a_story_is_saved_and_the_clock_ticks_Then_the_save_succeeds_and_a_later_tick_embeds_it()
    {
        var byline = await factory.AddBylineAsync("Outage Writer");
        var story = await factory.PutStoryAsync("Written in an outage", StoryStatus.Published, bylineId: byline, slug: "written-in-an-outage");
        factory.Embeddings.Failing = true;
        try
        {
            using var client = Browser.CreateClient(factory);
            var cookie = await AdminStories.SignInAsync(factory, client, "dana.index.outage@example.org", StaffRoleName.Admin);
            var body = WriteStoryTests.Fields(byline, story.Version);
            body["headline"] = "Saved in an outage";
            body["slug"] = "written-in-an-outage";
        body["placement"] = "latest";
            using var saved = await AdminStories.SendAsync(client, HttpMethod.Post, $"{AdminStories.Path}/{story.Id}/update", cookie, body);
            Assert.Equal(HttpStatusCode.OK, saved.StatusCode);
            await factory.IndexAsync();
        }
        finally
        {
            factory.Embeddings.Failing = false;
        }

        var fields = WriteStoryTests.Fields();
        factory.Embeddings.Give($"Saved in an outage\n\n{fields["summary"]}\n\n{fields["text"]}", SearchFactory.Axis(6));
        factory.Embeddings.Give("power cut", SearchFactory.Axis(6));
        Assert.Empty(SearchFactory.Titles(await factory.SearchAsync("power cut"), "stories", "headline"));

        await factory.IndexAsync();

        Assert.Equal(["Saved in an outage"], SearchFactory.Titles(await factory.SearchAsync("power cut"), "stories", "headline"));
    }
}
