using System.Net;
using System.Text.Json;
using System.Threading.Channels;
using ChristianFitness.Api.Scheduling;
using ChristianFitness.Api.Tests.Account;
using ChristianFitness.Api.Tests.Profiles;
using ChristianFitness.Application.Abstractions;
using ChristianFitness.Application.Content;
using ChristianFitness.Application.Seeding;
using ChristianFitness.Domain.Newsletter;
using ChristianFitness.Infrastructure.Persistence;
using Microsoft.EntityFrameworkCore;
using Microsoft.Extensions.DependencyInjection;
using Microsoft.Extensions.DependencyInjection.Extensions;
using Microsoft.Extensions.Hosting;
using Microsoft.Extensions.Time.Testing;

namespace ChristianFitness.Api.Tests.Content;

/// <summary>
/// L2-084 (ADR 0119), as a release runs it: what the import adds is what members and visitors read
/// through the API, and importing sends no email and raises no notification, even with a confirmed
/// newsletter subscriber, a member following a listed organizer and the scheduler running.
/// </summary>
public sealed class ContentImportApiTests(ContentImportApiTests.Factory factory) : IClassFixture<ContentImportApiTests.Factory>
{
    public sealed class Factory : ApiFactory
    {
        public FakeTimeProvider Time { get; } = new(new DateTimeOffset(2026, 11, 29, 15, 0, 0, TimeSpan.Zero));

        protected override void ConfigureServices(IServiceCollection services)
        {
            services.RemoveAll<TimeProvider>();
            services.AddSingleton<TimeProvider>(Time);
            services.AddPublishingClock();
        }

        internal PublishingClock Clock => Services.GetServices<IHostedService>().OfType<PublishingClock>().Single();
    }

    private static CancellationToken Token => TestContext.Current.CancellationToken;

    private const string Source = "https://club.example.org/run";

    private static ContentSet Sample(bool withEventAndStory) => new(
        [new("api-club", "organization", "Api Sample Club", "A club", "Toronto", "About the club.", ["Running"], "https://club.example.org", "https://club.example.org/about")],
        withEventAndStory
            ? [new("api-run", "Api Sample Run", "run", "2026-12-12", "10:00", "Sample Park", "Downtown, Toronto", null, "A run.", "api-club", "https://club.example.org/sign-up", Source)]
            : [],
        withEventAndStory
            ? [new("api-rd", "Api Dietitian", "Registered Dietitian", "Nutrition", "RD", "Toronto", "See their website", "About them.", "https://rd.example.org", "https://rd.example.org/about")]
            : [],
        withEventAndStory
            ? [new("api-story", "events", "lead", "Api story", "A summary.", $"Read [the page]({Source}).", "api-story", Source)]
            : []);

    private async Task<ContentImportReport> ImportAsync(ContentSet content)
    {
        using var scope = factory.Services.CreateScope();
        var services = scope.ServiceProvider;
        var db = services.GetRequiredService<AppDbContext>();
        var time = services.GetRequiredService<TimeProvider>();
        await new SeedRunner([new SystemAccountSeed(time), new BylineSeed(time)], db).RunAsync(Token);
        return await new ContentImporter(db, time, services.GetRequiredService<IImageStore>()).RunAsync(content, Token);
    }

    private static async Task<JsonElement> ReadAsync(HttpClient client, string? cookie, string path)
    {
        using var response = await Browser.SendAsync(client, HttpMethod.Get, path, cookie);
        Assert.Equal(HttpStatusCode.OK, response.StatusCode);
        return JsonSerializer.Deserialize<JsonElement>(await response.Content.ReadAsStringAsync(Token));
    }

    [Fact]
    public async Task Given_a_subscriber_and_a_follower_When_content_is_imported_and_the_clock_ticks_Then_it_is_served_and_nothing_is_sent_or_notified()
    {
        // A confirmed subscriber, and a member who follows the organizer before its event arrives.
        await ImportAsync(Sample(withEventAndStory: false));
        using (var scope = factory.Services.CreateScope())
        {
            var db = scope.ServiceProvider.GetRequiredService<AppDbContext>();
            var subscription = NewsletterSubscription.Request("reader@example.org", factory.Time.GetUtcNow());
            subscription.Confirm(factory.Time.GetUtcNow());
            db.NewsletterSubscriptions.Add(subscription);
            await db.SaveChangesAsync(Token);
        }

        using var client = Browser.CreateClient(factory);
        var cookie = await OwnProfileTests.JoinedAsync(client, JoinTests.Details("follower.import@example.org"));
        var club = ContentSet.IdOf("listing:api-club");
        using var followed = await Browser.SendAsync(client, HttpMethod.Put, $"/api/directory/{club}/follow", cookie);
        Assert.True(followed.IsSuccessStatusCode, $"{followed.StatusCode}");
        var sentBefore = factory.Emails.Sent().Count;

        var report = await ImportAsync(Sample(withEventAndStory: true));
        var ticks = Channel.CreateUnbounded<PublishingTick>();
        factory.Clock.Ticked += (_, tick) => ticks.Writer.TryWrite(tick);
        factory.Time.Advance(PublishingClock.Interval);
        using var timeout = CancellationTokenSource.CreateLinkedTokenSource(Token);
        timeout.CancelAfter(TimeSpan.FromSeconds(30));
        Assert.True((await ticks.Reader.ReadAsync(timeout.Token)).Held);

        Assert.Equal((3, 0), (report.Added, report.Skipped.Count));
        var events = await ReadAsync(client, cookie, "/api/events");
        var external = Assert.Single(events.GetProperty("events").EnumerateArray());
        Assert.Equal(Source, external.GetProperty("external").GetProperty("sourceUrl").GetString());
        var story = await ReadAsync(client, null, "/api/public/stories/api-story");
        Assert.Equal("CF Team", story.GetProperty("author").GetString());
        var services = await ReadAsync(client, cookie, "/api/services");
        Assert.Equal("Api Dietitian", Assert.Single(services.GetProperty("services").EnumerateArray()).GetProperty("name").GetString());
        var profile = await ReadAsync(client, cookie, $"/api/directory/{club}");
        Assert.True(profile.GetProperty("isVerified").GetBoolean());

        Assert.Equal(sentBefore, factory.Emails.Sent().Count);
        using var after = factory.Services.CreateScope();
        var stored = after.ServiceProvider.GetRequiredService<AppDbContext>();
        Assert.Empty(await stored.Notifications.ToListAsync(Token));
        Assert.Empty(await stored.IssueDeliveries.ToListAsync(Token));
    }
}
