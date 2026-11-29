using System.Net;
using System.Net.Http.Json;
using System.Text.Json;
using ChristianFitness.Api.Tests.Account;
using ChristianFitness.Api.Tests.Admin;
using ChristianFitness.Api.Tests.Events;
using ChristianFitness.Api.Tests.Profiles;
using ChristianFitness.Domain.Directory;
using ChristianFitness.Domain.Members;
using ChristianFitness.Domain.Services;
using ChristianFitness.Infrastructure.Persistence;
using Microsoft.Extensions.DependencyInjection;

namespace ChristianFitness.Api.Tests.Services;

/// <summary>
/// L2-083 (ADR 0121): a professional listed from what they publish themselves has no account here.
/// Members see where the facts came from and reach them on their own site; Christian Fitness sends
/// them no message or booking.
/// </summary>
public sealed class SourcedProfessionalTests(RegisterForEventFactory factory) : IClassFixture<RegisterForEventFactory>
{
    private const string Site = "https://dietitian.example.org/book";
    private const string Source = "https://dietitian.example.org/about";

    private async Task<(Guid Service, Guid Directory)> ListedAsync(string name, bool linked = false)
    {
        using var scope = factory.Services.CreateScope();
        var db = scope.ServiceProvider.GetRequiredService<AppDbContext>();
        var now = factory.Time.GetUtcNow();
        var service = ServiceListing.FromPublicSource(
            Guid.NewGuid(), name, "Registered Dietitian", ServiceCategory.Nutrition, "RD", "Toronto", "See their website", "About them.", Site, Source, now);
        db.ServiceListings.Add(service);
        // An ownerless directory listing that is not theirs must not be linked to them.
        var other = DirectoryListing.CreateDraft(Guid.NewGuid(), ListingKind.Company, $"Unrelated to {name}", "A studio", "Toronto", [], now);
        other.Publish(now);
        if (linked)
        {
            db.Entry(other).Property(l => l.ServiceListingId).CurrentValue = service.Id;
        }

        db.DirectoryListings.Add(other);
        await db.SaveChangesAsync(TestContext.Current.CancellationToken);
        return (service.Id, other.Id);
    }

    private async Task<(HttpClient Client, string Cookie)> MemberAsync(string email)
    {
        var client = Browser.CreateClient(factory);
        return (client, await OwnProfileTests.JoinedAsync(client, JoinTests.Details(email)));
    }

    private static async Task<(HttpStatusCode Status, JsonElement Body)> SendAsync(HttpClient client, string cookie, HttpMethod method, string path, object? body = null)
    {
        using var response = await AdminEvents.SendAsync(client, method, path, cookie, body);
        var text = await response.Content.ReadAsStringAsync(TestContext.Current.CancellationToken);
        return (response.StatusCode, text.Length == 0 ? default : JsonSerializer.Deserialize<JsonElement>(text));
    }

    [Fact]
    public async Task Given_a_sourced_professional_When_a_member_opens_them_Then_it_names_the_source_offers_their_link_and_links_no_unrelated_listing()
    {
        var (service, _) = await ListedAsync("Ada Source");
        var (client, cookie) = await MemberAsync("sourced.read@example.org");

        var (status, body) = await SendAsync(client, cookie, HttpMethod.Get, $"/api/services/{service}");
        var link = await SendAsync(client, cookie, HttpMethod.Get, $"/api/services/{service}/contact-link");

        Assert.Equal(HttpStatusCode.OK, status);
        Assert.Equal(Source, body.GetProperty("sourceUrl").GetString());
        Assert.True(body.GetProperty("hasContactLink").GetBoolean());
        Assert.Equal(JsonValueKind.Null, body.GetProperty("directoryListingId").ValueKind);
        Assert.Equal(Site, link.Body.GetProperty("url").GetString());
    }

    [Fact]
    public async Task Given_two_sourced_professionals_with_their_own_directory_listings_When_a_member_browses_Then_each_links_only_its_own()
    {
        var (first, firstEntry) = await ListedAsync("Dee Source", linked: true);
        var (second, secondEntry) = await ListedAsync("Eve Source", linked: true);
        var (client, cookie) = await MemberAsync("sourced.links@example.org");

        var (_, body) = await SendAsync(client, cookie, HttpMethod.Get, "/api/services?category=Nutrition");

        var links = body.GetProperty("services").EnumerateArray().ToDictionary(s => s.GetProperty("id").GetGuid(), s => s.GetProperty("directoryListingId").ToString());
        Assert.Equal((firstEntry.ToString(), secondEntry.ToString()), (links[first], links[second]));
    }

    [Fact]
    public async Task Given_a_sourced_professional_When_a_member_messages_or_books_them_Then_both_are_refused_professional_not_linked()
    {
        var (service, _) = await ListedAsync("Bea Source");
        var (client, cookie) = await MemberAsync("sourced.message@example.org");

        var message = await SendAsync(client, cookie, HttpMethod.Post, $"/api/services/{service}/conversation");
        var booking = await SendAsync(client, cookie, HttpMethod.Post, $"/api/services/{service}/booking-requests", new { kind = "one-on-one", when = "Weekday mornings" });

        Assert.Equal((HttpStatusCode.Conflict, "professional_not_linked"), (message.Status, message.Body.GetProperty("code").GetString()));
        Assert.Equal((HttpStatusCode.Conflict, "professional_not_linked"), (booking.Status, booking.Body.GetProperty("code").GetString()));
    }

    [Fact]
    public async Task Given_a_sourced_professional_When_an_Admin_empties_their_link_Then_it_is_refused_and_the_link_stays()
    {
        var (service, _) = await ListedAsync("Cora Source");
        var staff = Browser.CreateClient(factory);
        await Staff.CreateAsync(factory, staff, "dana.sourced@example.org", StaffRoleName.Admin);
        using var signedIn = await Staff.SignInWithGoogleAsync(factory, staff, "dana.sourced@example.org");
        var edit = new { name = "Cora Source", role = "Registered Dietitian", category = "Nutrition", where = "Toronto", price = "$90", credentials = "RD", about = "About them.", contactUrl = "" };

        var refused = await SendAsync(staff, Staff.Cookie(signedIn), HttpMethod.Put, $"/api/admin/services/listings/{service}", edit);

        Assert.Equal(HttpStatusCode.BadRequest, refused.Status);
        Assert.Contains("contact_link_invalid", refused.Body.GetProperty("fieldCodes").ToString(), StringComparison.Ordinal);
        using var scope = factory.Services.CreateScope();
        var stored = await scope.ServiceProvider.GetRequiredService<AppDbContext>().ServiceListings.FindAsync([service], TestContext.Current.CancellationToken);
        Assert.Equal(Site, stored!.ContactUrl);
    }
}
