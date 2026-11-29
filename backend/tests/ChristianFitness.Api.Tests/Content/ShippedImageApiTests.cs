using System.Net;
using ChristianFitness.Application.Abstractions;
using ChristianFitness.Application.Content;
using ChristianFitness.Infrastructure;
using Microsoft.Extensions.DependencyInjection;
using Microsoft.Extensions.DependencyInjection.Extensions;

namespace ChristianFitness.Api.Tests.Content;

/// <summary>
/// L2-086 (ADR 0125): the image built into a release is served to visitors by the real image store,
/// with nothing written to its directory, since the release job has none of the app's storage.
/// </summary>
public sealed class ShippedImageApiTests(ShippedImageApiTests.Factory factory) : IClassFixture<ShippedImageApiTests.Factory>
{
    public sealed class Factory : ApiFactory
    {
        protected override void ConfigureServices(IServiceCollection services)
        {
            services.RemoveAll<IImageStore>();
            services.AddImageStore();
        }
    }

    private static CancellationToken Token => TestContext.Current.CancellationToken;

    [Fact]
    public async Task Given_nothing_uploaded_When_a_visitor_asks_for_the_shipped_image_Then_it_is_served_as_a_JPEG()
    {
        using var client = Browser.CreateClient(factory);

        using var response = await Browser.SendAsync(client, HttpMethod.Get, $"/api/stories/images/{ContentSet.FeaturedImageKey}", null);

        Assert.Equal(HttpStatusCode.OK, response.StatusCode);
        Assert.Equal("image/jpeg", response.Content.Headers.ContentType?.MediaType);
        var bytes = await response.Content.ReadAsByteArrayAsync(Token);
        Assert.Equal(new byte[] { 0xFF, 0xD8, 0xFF }, bytes.Take(3));
    }
}
