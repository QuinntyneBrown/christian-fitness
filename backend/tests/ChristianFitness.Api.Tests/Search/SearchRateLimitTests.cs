// Acceptance Test
// Traces to: L2-090 AC12; L2-034 AC4, AC5
// Description: searches count toward public-reads per client address, with a session or without.
using System.Net;
using System.Net.Http.Json;
using System.Text.Json;
using ChristianFitness.Api.Tests.Account;
using ChristianFitness.Api.Tests.Profiles;

namespace ChristianFitness.Api.Tests.Search;

/// <summary>
/// L2-090 AC12 (ADR 0126, ADR 0127): a search needs no account and counts toward the
/// <c>public-reads</c> window of its client address, 120 a minute, whether or not the caller is
/// signed in; anonymous story reads from that address share the window. A signed-in member's other
/// reads stay uncounted. Each test asks from its own address.
/// </summary>
public sealed class SearchRateLimitTests(SearchFactory factory) : IClassFixture<SearchFactory>
{
    private const int Limit = 120;

    private static async Task<HttpStatusCode[]> TimesAsync(HttpClient client, string path, int times, string? cookie = null)
    {
        var statuses = new HttpStatusCode[times];
        for (var i = 0; i < times; i++)
        {
            using var response = await Browser.SendAsync(client, HttpMethod.Get, path, cookie);
            statuses[i] = response.StatusCode;
        }

        return statuses;
    }

    private async Task<(HttpClient Client, string Cookie)> MemberFromAsync(string email, string address)
    {
        var client = Browser.CreateClient(factory);
        var cookie = await OwnProfileTests.JoinedAsync(client, JoinTests.Details(email));
        client.DefaultRequestHeaders.Add(ApiFactory.ClientAddressHeader, address);
        return (client, cookie);
    }

    [Fact]
    public async Task Given_a_signed_in_member_who_searched_120_times_When_they_search_again_Then_it_is_refused_with_too_many_requests()
    {
        var (client, cookie) = await MemberFromAsync("ruth.search.limit@example.org", "203.0.113.81");
        using var _ = client;

        var statuses = await TimesAsync(client, $"{SearchFactory.Path}?q=", Limit, cookie);
        using var refused = await Browser.SendAsync(client, HttpMethod.Get, $"{SearchFactory.Path}?q=", cookie);

        Assert.All(statuses, status => Assert.Equal(HttpStatusCode.OK, status));
        Assert.Equal(HttpStatusCode.TooManyRequests, refused.StatusCode);
        var problem = await refused.Content.ReadFromJsonAsync<JsonElement>(TestContext.Current.CancellationToken);
        Assert.Equal("too_many_requests", problem.GetProperty("code").GetString());
        Assert.Single(refused.Headers.GetValues("Retry-After"));
    }

    [Fact]
    public async Task Given_60_anonymous_reads_and_60_member_searches_from_one_address_When_the_member_searches_again_Then_it_is_refused()
    {
        using var visitor = Browser.CreateClient(factory);
        visitor.DefaultRequestHeaders.Add(ApiFactory.ClientAddressHeader, "203.0.113.82");
        var (member, cookie) = await MemberFromAsync("amos.search.shared@example.org", "203.0.113.82");
        using var _ = member;

        var reads = await TimesAsync(visitor, "/api/public/most-read-stories", Limit / 2);
        var searches = await TimesAsync(member, $"{SearchFactory.Path}?q=", Limit / 2, cookie);
        using var refused = await Browser.SendAsync(member, HttpMethod.Get, $"{SearchFactory.Path}?q=", cookie);

        Assert.All(reads.Concat(searches), status => Assert.Equal(HttpStatusCode.OK, status));
        Assert.Equal(HttpStatusCode.TooManyRequests, refused.StatusCode);
    }

    [Fact]
    public async Task Given_a_signed_in_member_at_the_search_limit_When_they_read_most_read_Then_it_is_answered()
    {
        var (client, cookie) = await MemberFromAsync("lydia.search.other@example.org", "203.0.113.83");
        using var _ = client;
        await TimesAsync(client, $"{SearchFactory.Path}?q=", Limit + 1, cookie);

        var statuses = await TimesAsync(client, "/api/public/most-read-stories", 5, cookie);

        Assert.All(statuses, status => Assert.Equal(HttpStatusCode.OK, status));
    }
}
