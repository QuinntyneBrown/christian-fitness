using System.Net;
using System.Net.Http.Json;
using System.Text.Json;
using ChristianFitness.Api.Tests.Account;
using ChristianFitness.Api.Tests.Profiles;
using ChristianFitness.Domain.Events;
using ChristianFitness.Infrastructure.Persistence;
using Microsoft.EntityFrameworkCore;
using Microsoft.Extensions.DependencyInjection;

namespace ChristianFitness.Api.Tests.Events;

/// <summary>
/// L2-082 (ADR 0120): another organizer's event shows where to sign up and where its facts came
/// from, and Christian Fitness takes no registration for it.
/// </summary>
public sealed class ExternalEventTests(RegisterForEventFactory factory) : IClassFixture<RegisterForEventFactory>
{
    private const string Source = "https://organizer.example.org/race";
    private const string SignUp = "https://organizer.example.org/race/sign-up";

    private async Task<Guid> AddExternalAsync(string title, string? price)
    {
        var id = await factory.AddEventAsync(title, capacity: Event.CapacityMax);
        using var scope = factory.Services.CreateScope();
        var db = scope.ServiceProvider.GetRequiredService<AppDbContext>();
        var e = await db.Events.SingleAsync(x => x.Id == id, TestContext.Current.CancellationToken);
        e.ListFrom(Source, SignUp, price);
        await db.SaveChangesAsync(TestContext.Current.CancellationToken);
        return id;
    }

    private async Task<(HttpClient Client, string Cookie)> MemberAsync(string email)
    {
        var client = Browser.CreateClient(factory);
        var cookie = await OwnProfileTests.JoinedAsync(client, JoinTests.Details(email));
        return (client, cookie);
    }

    private static async Task<JsonElement> ReadAsync(HttpClient client, string cookie, HttpMethod method, string path, HttpStatusCode expected)
    {
        using var response = await Browser.SendAsync(client, method, path, cookie);
        Assert.Equal(expected, response.StatusCode);
        return await response.Content.ReadFromJsonAsync<JsonElement>(TestContext.Current.CancellationToken);
    }

    private static (string?, string?, string?) ExternalOf(JsonElement e)
    {
        var external = e.GetProperty("external");
        return (external.GetProperty("signUpUrl").GetString(), external.GetProperty("sourceUrl").GetString(), external.GetProperty("price").GetString());
    }

    [Fact]
    public async Task Given_another_organizers_event_When_a_member_opens_it_Then_it_names_the_sign_up_page_the_source_and_the_published_price()
    {
        var id = await AddExternalAsync("Santa Shuffle", "$30");
        var (client, cookie) = await MemberAsync("external.detail@example.org");

        var detail = await ReadAsync(client, cookie, HttpMethod.Get, $"/api/events/{id}", HttpStatusCode.OK);

        Assert.Equal((SignUp, Source, "$30"), ExternalOf(detail));
    }

    [Fact]
    public async Task Given_another_organizers_event_When_a_member_registers_Then_it_is_refused_external_event_and_nothing_is_kept()
    {
        var id = await AddExternalAsync("Boxing Day Run", null);
        var (client, cookie) = await MemberAsync("external.register@example.org");

        var refusal = await ReadAsync(client, cookie, HttpMethod.Post, $"/api/events/{id}/registrations", HttpStatusCode.Conflict);

        Assert.Equal("external_event", refusal.GetProperty("code").GetString());
        using var scope = factory.Services.CreateScope();
        var db = scope.ServiceProvider.GetRequiredService<AppDbContext>();
        Assert.False(await db.Registrations.AnyAsync(r => r.EventId == id, TestContext.Current.CancellationToken));
    }

    [Fact]
    public async Task Given_both_kinds_of_event_When_a_member_lists_them_Then_only_the_other_organizers_one_is_marked_external()
    {
        var external = await AddExternalAsync("Zzz Listed Elsewhere", null);
        var ours = await factory.AddEventAsync("Zzz Our Own");
        var (client, cookie) = await MemberAsync("external.list@example.org");

        var page = await ReadAsync(client, cookie, HttpMethod.Get, "/api/events?search=zzz", HttpStatusCode.OK);

        var rows = page.GetProperty("events").EnumerateArray().ToDictionary(e => e.GetProperty("id").GetGuid());
        Assert.Equal((SignUp, Source, null), ExternalOf(rows[external]));
        Assert.Equal(JsonValueKind.Null, rows[ours].GetProperty("external").ValueKind);
    }
}
