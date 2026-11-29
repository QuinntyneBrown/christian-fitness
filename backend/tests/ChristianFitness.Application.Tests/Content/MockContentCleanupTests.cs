using ChristianFitness.Application.Content;
using ChristianFitness.Domain.News;
using ChristianFitness.Infrastructure.Persistence;
using Microsoft.EntityFrameworkCore;
using Microsoft.Extensions.Time.Testing;

namespace ChristianFitness.Application.Tests.Content;

/// <summary>
/// L2-085 (ADR 0123): once, the four made-up bylines an earlier release seeded are removed. One a
/// story runs under stays, one an Admin has rewritten stays, and CF Team and any other byline stay.
/// </summary>
public sealed class MockContentCleanupTests : IDisposable
{
    private static readonly Guid Naomi = new("0193a9c0-0000-7000-8000-0000000b7001");
    private static readonly Guid Priya = new("0193a9c0-0000-7000-8000-0000000b7002");
    private static readonly Guid Marcus = new("0193a9c0-0000-7000-8000-0000000b7003");
    private static readonly Guid Ruth = new("0193a9c0-0000-7000-8000-0000000b7004");
    private static readonly Guid Team = new("0193a9c0-0000-7000-8000-0000000b7005");

    private static CancellationToken Token => TestContext.Current.CancellationToken;

    private readonly FakeTimeProvider _time = new(new DateTimeOffset(2026, 11, 29, 15, 0, 0, TimeSpan.Zero));
    private readonly AppDbContext _db = new(new DbContextOptionsBuilder<AppDbContext>().UseInMemoryDatabase($"cleanup-{Guid.NewGuid():N}").Options);

    public void Dispose() => _db.Dispose();

    /// <summary>The five bylines as the earlier release seeded them.</summary>
    private async Task SeedEarlierReleaseAsync()
    {
        (Guid, string, string)[] earlier =
        [
            (Naomi, "Naomi Clarke", "Writes about community, church sport and the people behind both."),
            (Priya, "Priya Raman", "Nutrition writer and meal-prep volunteer in Mississauga."),
            (Marcus, "Marcus Bell", "Personal trainer who writes beginner guides and profiles of our professionals."),
            (Ruth, "Pastor Ruth Adeyemi", "Pastor and writer on faith, rest and the body."),
            (Team, "CF Team", "Notices and event news from the Christian Fitness team."),
        ];
        foreach (var (id, name, bio) in earlier)
        {
            _db.Bylines.Add(Byline.Create(id, name, bio, null, _time.GetUtcNow()));
        }

        await _db.SaveChangesAsync(Token);
    }

    private Task<int> CleanAsync() => new MockContentCleanup(_db, _time).RunAsync(Token);

    private Task<List<Guid>> BylinesAsync() => _db.Bylines.OrderBy(b => b.Id).Select(b => b.Id).ToListAsync(Token);

    [Fact]
    public async Task Given_an_earlier_releases_bylines_When_cleaned_Then_only_CF_Team_stays_and_each_removal_is_audited()
    {
        await SeedEarlierReleaseAsync();

        var removed = await CleanAsync();

        Assert.Equal(4, removed);
        Assert.Equal([Team], await BylinesAsync());
        Assert.Equal(
            [Naomi, Priya, Marcus, Ruth],
            await _db.AuditEntries.Where(a => a.Action == "byline.removed").OrderBy(a => a.RecordId).Select(a => a.RecordId).ToListAsync(Token));
    }

    [Fact]
    public async Task Given_one_byline_runs_a_story_and_one_was_rewritten_When_cleaned_Then_both_stay()
    {
        await SeedEarlierReleaseAsync();
        _db.Stories.Add(Story.Create(Naomi, "A story under Naomi", _time.GetUtcNow()));
        (await _db.Bylines.SingleAsync(b => b.Id == Priya, Token)).Describe("Priya R.", "A real writer now.", null);
        await _db.SaveChangesAsync(Token);

        var removed = await CleanAsync();

        Assert.Equal(2, removed);
        Assert.Equal([Naomi, Priya, Team], await BylinesAsync());
    }

    [Fact]
    public async Task Given_the_cleanup_has_run_When_it_runs_again_after_a_byline_returns_Then_it_removes_nothing()
    {
        await SeedEarlierReleaseAsync();
        await CleanAsync();
        _db.Bylines.Add(Byline.Create(Marcus, "Marcus Bell", "Personal trainer who writes beginner guides and profiles of our professionals.", null, _time.GetUtcNow()));
        await _db.SaveChangesAsync(Token);

        var removed = await CleanAsync();

        Assert.Equal(0, removed);
        Assert.Equal([Marcus, Team], await BylinesAsync());
    }
}
