// Acceptance Test
// Traces to: L2-090 AC3, AC4, AC10, AC11; L2-091 AC2, AC3, AC4
// Description: GET /api/public/search ranks stories, events and listings by meaning (ADR 0127).
using System.Net;
using System.Net.Http.Json;
using System.Text.Json;
using ChristianFitness.Api.Tests.Stories;
using ChristianFitness.Domain.Directory;
using ChristianFitness.Domain.News;
using ChristianFitness.Domain.Search;
using ChristianFitness.Infrastructure.Persistence;
using Microsoft.EntityFrameworkCore;
using Microsoft.Extensions.DependencyInjection;

namespace ChristianFitness.Api.Tests.Search;

/// <summary>The API with a way to give items their embeddings, as the index would.</summary>
public class SearchFactory : StoriesFactory
{
    public const string Path = "/api/public/search";

    /// <summary>A unit vector of 12 dimensions, <paramref name="similarity"/> from axis <paramref name="axis"/>.</summary>
    public static float[] Near(int axis, double similarity)
    {
        var v = new float[12];
        v[axis] = (float)similarity;
        v[11 - axis == axis ? 0 : 11 - axis] = (float)Math.Sqrt(1 - (similarity * similarity));
        return v;
    }

    public static float[] Axis(int axis) => Near(axis, 1);

    internal async Task EmbedAsync(SearchKind kind, Guid id, float[] vector)
    {
        using var scope = Services.CreateScope();
        var db = scope.ServiceProvider.GetRequiredService<AppDbContext>();
        db.SearchEmbeddings.Add(SearchEmbedding.Create(kind, id, vector, "hash", Time.GetUtcNow()));
        await db.SaveChangesAsync(TestContext.Current.CancellationToken);
    }

    internal async Task<Story> StoryAsync(string headline, float[] vector, StoryStatus status = StoryStatus.Published, bool unpublished = false)
    {
        var story = await PutStoryAsync(headline, status, Time.GetUtcNow().AddDays(-1), slug: Slug(headline), unpublished: unpublished, publishAt: Time.GetUtcNow().AddDays(2));
        await EmbedAsync(SearchKind.Story, story.Id, vector);
        return story;
    }

    internal async Task<Guid> EventAsync(string title, float[] vector, DateTimeOffset? startsAt = null, bool published = true, bool cancelled = false)
    {
        var id = await AddStoryEventAsync(title, startsAt ?? Time.GetUtcNow().AddDays(5), published);
        if (cancelled)
        {
            using var scope = Services.CreateScope();
            var db = scope.ServiceProvider.GetRequiredService<AppDbContext>();
            (await db.Events.SingleAsync(e => e.Id == id, TestContext.Current.CancellationToken)).Cancel();
            await db.SaveChangesAsync(TestContext.Current.CancellationToken);
        }

        await EmbedAsync(SearchKind.Event, id, vector);
        return id;
    }

    internal async Task<Guid> ListingAsync(string name, float[] vector, ListingStatus status = ListingStatus.Published)
    {
        var id = await AddListingAsync(ListingKind.Organization, name, status);
        await EmbedAsync(SearchKind.Listing, id, vector);
        return id;
    }

    internal async Task<JsonElement> SearchAsync(string q)
    {
        using var client = Browser.CreateClient(this);
        using var response = await Browser.SendAsync(client, HttpMethod.Get, $"{Path}?q={Uri.EscapeDataString(q)}", null);
        Assert.Equal(HttpStatusCode.OK, response.StatusCode);
        return await response.Content.ReadFromJsonAsync<JsonElement>(TestContext.Current.CancellationToken);
    }

    internal static string[] Titles(JsonElement answer, string kind, string field) =>
        [.. answer.GetProperty(kind).EnumerateArray().Select(r => r.GetProperty(field).GetString()!)];

    private static string Slug(string headline) =>
        new string([.. headline.ToLowerInvariant().Select(c => char.IsAsciiLetterOrDigit(c) ? c : '-')]).Trim('-');
}

/// <summary>
/// L2-091 AC2, AC3 and L2-090 AC4, AC10: the items closest in meaning come first, at most six stories
/// and four events and listings, only those anyone can see, and none below the floor (0.3). Each test
/// ranks along its own axis, so tests sharing the store do not meet.
/// </summary>
public sealed class SiteSearchTests(SearchFactory factory) : IClassFixture<SearchFactory>
{
    [Fact]
    public async Task Given_stories_close_in_meaning_When_searched_Then_the_six_closest_come_first_and_one_below_the_floor_does_not()
    {
        factory.Embeddings.Give("how do I start running", SearchFactory.Axis(0));
        await factory.StoryAsync("Couch to 5K in nine weeks", SearchFactory.Near(0, 0.95));
        await factory.StoryAsync("Twelve churches run the Toronto Half", SearchFactory.Near(0, 0.99));
        await factory.StoryAsync("Shoes for a first race", SearchFactory.Near(0, 0.9));
        await factory.StoryAsync("Pace and breathing", SearchFactory.Near(0, 0.8));
        await factory.StoryAsync("A walk-run plan", SearchFactory.Near(0, 0.7));
        await factory.StoryAsync("Running in the cold", SearchFactory.Near(0, 0.6));
        await factory.StoryAsync("The seventh closest", SearchFactory.Near(0, 0.5));
        await factory.StoryAsync("Start running with a prayer, but about baking", SearchFactory.Near(0, 0.2));

        var answer = await factory.SearchAsync("how do I start running");

        Assert.Equal(
            ["Twelve churches run the Toronto Half", "Couch to 5K in nine weeks", "Shoes for a first race", "Pace and breathing", "A walk-run plan", "Running in the cold"],
            SearchFactory.Titles(answer, "stories", "headline"));
        Assert.Equal(["stories", "events", "listings"], AdminStories.Keys(answer));
        Assert.Equal(["slug", "section", "headline"], AdminStories.Keys(answer.GetProperty("stories")[0]));
        Assert.Equal("twelve-churches-run-the-toronto-half", answer.GetProperty("stories")[0].GetProperty("slug").GetString());
    }

    [Fact]
    public async Task Given_items_readers_cannot_see_When_searched_Then_only_published_stories_upcoming_events_and_published_listings_answer()
    {
        factory.Embeddings.Give("rest and recovery", SearchFactory.Axis(1));
        await factory.StoryAsync("Published rest", SearchFactory.Axis(1));
        await factory.StoryAsync("Draft rest", SearchFactory.Axis(1), StoryStatus.Draft);
        await factory.StoryAsync("In review rest", SearchFactory.Axis(1), StoryStatus.InReview);
        await factory.StoryAsync("Scheduled rest", SearchFactory.Axis(1), StoryStatus.Scheduled);
        await factory.StoryAsync("Unpublished rest", SearchFactory.Axis(1), unpublished: true);
        await factory.EventAsync("Upcoming stretch", SearchFactory.Axis(1));
        await factory.EventAsync("Draft stretch", SearchFactory.Axis(1), published: false);
        await factory.EventAsync("Cancelled stretch", SearchFactory.Axis(1), cancelled: true);
        await factory.EventAsync("Started stretch", SearchFactory.Axis(1), startsAt: factory.Time.GetUtcNow().AddMinutes(-1));
        await factory.ListingAsync("Published recovery clinic", SearchFactory.Axis(1));
        await factory.ListingAsync("Draft recovery clinic", SearchFactory.Axis(1), ListingStatus.Draft);
        await factory.ListingAsync("Removed recovery clinic", SearchFactory.Axis(1), ListingStatus.Removed);

        var answer = await factory.SearchAsync("rest and recovery");

        Assert.Equal(["Published rest"], SearchFactory.Titles(answer, "stories", "headline"));
        Assert.Equal(["Upcoming stretch"], SearchFactory.Titles(answer, "events", "title"));
        Assert.Equal(["Published recovery clinic"], SearchFactory.Titles(answer, "listings", "name"));
        Assert.Equal(["id", "title", "startsAt"], AdminStories.Keys(answer.GetProperty("events")[0]));
        Assert.Equal(["id", "name", "kind"], AdminStories.Keys(answer.GetProperty("listings")[0]));
        Assert.Equal("organization", answer.GetProperty("listings")[0].GetProperty("kind").GetString());
    }

    [Fact]
    public async Task Given_five_close_events_and_listings_When_searched_Then_the_four_closest_of_each_answer()
    {
        factory.Embeddings.Give("bootcamp in the park", SearchFactory.Axis(2));
        foreach (var (n, similarity) in new[] { (1, 0.99), (2, 0.9), (3, 0.8), (4, 0.7), (5, 0.6) })
        {
            await factory.EventAsync($"Bootcamp {n}", SearchFactory.Near(2, similarity));
            await factory.ListingAsync($"Trainer {n}", SearchFactory.Near(2, similarity));
        }

        var answer = await factory.SearchAsync("  bootcamp in the park  ");

        Assert.Equal(["Bootcamp 1", "Bootcamp 2", "Bootcamp 3", "Bootcamp 4"], SearchFactory.Titles(answer, "events", "title"));
        Assert.Equal(["Trainer 1", "Trainer 2", "Trainer 3", "Trainer 4"], SearchFactory.Titles(answer, "listings", "name"));
        Assert.Contains("bootcamp in the park", factory.Embeddings.Asked);
    }

    [Theory]
    [InlineData(101)]
    [InlineData(500)]
    public async Task Given_search_text_over_100_characters_When_searched_Then_it_is_refused_validation_failed_with_search_too_long(int length)
    {
        using var client = Browser.CreateClient(factory);

        using var response = await Browser.SendAsync(client, HttpMethod.Get, $"{SearchFactory.Path}?q={new string('x', length)}", null);

        Assert.Equal(HttpStatusCode.BadRequest, response.StatusCode);
        var problem = await response.Content.ReadFromJsonAsync<JsonElement>(TestContext.Current.CancellationToken);
        Assert.Equal("validation_failed", problem.GetProperty("code").GetString());
        Assert.Equal("search_too_long", problem.GetProperty("fieldCodes").GetProperty("q").GetString());
    }

    [Fact]
    public async Task Given_search_text_of_100_characters_after_trimming_When_searched_Then_it_is_answered()
    {
        var answer = await factory.SearchAsync($"  {new string('y', 100)}  ");

        Assert.Equal(JsonValueKind.Array, answer.GetProperty("stories").ValueKind);
    }
}

/// <summary>L2-090 AC3: blank text answers the four newest published stories and makes no embedding.</summary>
public sealed class SiteSearchLatestTests(SearchFactory factory) : IClassFixture<SearchFactory>
{
    [Fact]
    public async Task Given_blank_text_When_searched_Then_the_four_newest_published_stories_answer_and_nothing_is_embedded()
    {
        var at = factory.Time.GetUtcNow().AddDays(-3);
        foreach (var n in Enumerable.Range(1, 5))
        {
            await factory.PutStoryAsync($"Story {n}", StoryStatus.Published, at.AddHours(n), slug: $"story-{n}");
        }

        await factory.PutStoryAsync("Newest draft", StoryStatus.Draft, at.AddHours(9));
        await factory.EventAsync("Any event", SearchFactory.Axis(3));

        var answer = await factory.SearchAsync("   ");

        Assert.Equal(["Story 5", "Story 4", "Story 3", "Story 2"], SearchFactory.Titles(answer, "stories", "headline"));
        Assert.Empty(answer.GetProperty("events").EnumerateArray());
        Assert.Empty(answer.GetProperty("listings").EnumerateArray());
        Assert.Empty(factory.Embeddings.Asked);
    }
}

/// <summary>L2-091 AC4: when Azure OpenAI fails, search is refused 503 <c>search_unavailable</c> and nothing else answers.</summary>
public sealed class SiteSearchUnavailableTests(SearchFactory factory) : IClassFixture<SearchFactory>
{
    [Fact]
    public async Task Given_Azure_OpenAI_failing_When_searched_Then_it_is_refused_503_search_unavailable()
    {
        await factory.StoryAsync("Running together", SearchFactory.Axis(0));
        factory.Embeddings.Failing = true;
        using var client = Browser.CreateClient(factory);

        using var response = await Browser.SendAsync(client, HttpMethod.Get, $"{SearchFactory.Path}?q=Running", null);

        Assert.Equal(HttpStatusCode.ServiceUnavailable, response.StatusCode);
        var problem = await response.Content.ReadFromJsonAsync<JsonElement>(TestContext.Current.CancellationToken);
        Assert.Equal("search_unavailable", problem.GetProperty("code").GetString());
    }
}
