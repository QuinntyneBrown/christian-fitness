using System.Net;
using ChristianFitness.Infrastructure.Persistence;
using Microsoft.EntityFrameworkCore;
using Microsoft.Extensions.DependencyInjection;

namespace ChristianFitness.Api.Tests.CommunityPicks;

/// <summary>
/// L2-082 AC4 (ADR 0120): a pick's graphics name a price and the places left, which another
/// organizer's event does not have here, so it can be neither offered nor picked.
/// </summary>
public sealed class ExternalEventPickTests
{
    [Fact]
    public async Task Given_another_organizers_event_When_staff_list_and_pick_Then_it_is_neither_offered_nor_pickable()
    {
        using var factory = new CommunityPickFactory();
        var external = await factory.AddEventAsync("Listed elsewhere", TimeSpan.FromDays(2));
        var ours = await factory.AddEventAsync("Our own", TimeSpan.FromDays(3));
        using (var scope = factory.Services.CreateScope())
        {
            var db = scope.ServiceProvider.GetRequiredService<AppDbContext>();
            (await db.Events.SingleAsync(e => e.Id == external, TestContext.Current.CancellationToken))
                .ListFrom("https://organizer.example.org/run", "https://organizer.example.org/run", null);
            await db.SaveChangesAsync(TestContext.Current.CancellationToken);
        }

        using var client = Browser.CreateClient(factory);
        var cookie = await AdminCommunityPicks.SignInAsync(factory, client, "dana.pick.external@example.org");

        using var list = await AdminCommunityPicks.ListAsync(client, cookie);
        using var pick = await AdminCommunityPicks.RecordAsync(client, cookie, external, "A note.");

        var offered = (await AdminCommunityPicks.JsonAsync(list)).GetProperty("events").EnumerateArray();
        Assert.Equal([ours], offered.Select(e => e.GetProperty("id").GetGuid()));
        Assert.Equal(HttpStatusCode.Conflict, pick.StatusCode);
        Assert.Equal("external_event", (await AdminCommunityPicks.JsonAsync(pick)).GetProperty("code").GetString());
        Assert.Empty(await factory.PicksOfAsync(external));
    }
}
