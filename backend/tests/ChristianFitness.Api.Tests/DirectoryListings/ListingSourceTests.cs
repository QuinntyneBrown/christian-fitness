using ChristianFitness.Domain.Directory;
using ChristianFitness.Infrastructure.Persistence;
using Microsoft.Extensions.DependencyInjection;

namespace ChristianFitness.Api.Tests.DirectoryListings;

/// <summary>L2-081 AC2 (ADR 0122): a listing confirmed from a public page serves that page's address on its profile.</summary>
[Collection(DirectoryFixture.Name)]
public sealed class ListingSourceTests(DirectoryFactory factory)
{
    [Fact]
    public async Task Given_a_listing_confirmed_from_a_public_page_When_its_profile_is_read_Then_it_serves_the_page_and_is_verified()
    {
        await factory.ClearAsync();
        var id = await factory.AddListingAsync(ListingKind.Organization, "Sourced Club", verified: true);
        using (var scope = factory.Services.CreateScope())
        {
            var db = scope.ServiceProvider.GetRequiredService<AppDbContext>();
            (await db.DirectoryListings.FindAsync([id], TestContext.Current.CancellationToken))!.ConfirmedBy("https://club.example.org/about");
            await db.SaveChangesAsync(TestContext.Current.CancellationToken);
        }

        var (_, profile) = await ListingProfileTests.ReadAsync(factory, id);

        Assert.Equal(("https://club.example.org/about", true), (profile.GetProperty("sourceUrl").GetString(), profile.GetProperty("isVerified").GetBoolean()));
    }
}
