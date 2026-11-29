using ChristianFitness.Application.Abstractions;
using ChristianFitness.Domain.News;
using Microsoft.EntityFrameworkCore;

namespace ChristianFitness.Application.Seeding;

/// <summary>
/// The starting byline (L2-077 AC2; ADR 0094, ADR 0123): CF Team. It applies only on a deployment
/// that has no byline and whose audit trail names no byline, so once an Admin has added, edited or
/// removed any byline it never runs again: it restores nothing removed and overwrites nothing edited.
/// </summary>
public sealed class BylineSeed(TimeProvider time) : ISeed
{
    /// <summary>The audit record type every byline change is recorded as (ADR 0023).</summary>
    private const string RecordType = nameof(Byline);

    /// <summary>The CF Team byline, which every shipped story runs under (ADR 0123).</summary>
    public static readonly Guid TeamBylineId = new("0193a9c0-0000-7000-8000-0000000b7005");

    /// <summary>The starting set, by stable ids.</summary>
    public static readonly IReadOnlyList<(Guid Id, string Name, string Bio)> Starting =
    [
        (TeamBylineId, "CF Team", "Notices and event news from the Christian Fitness team."),
    ];

    public string Key => "starting bylines";

    public async Task<bool> ExistsAsync(IAppDbContext db, CancellationToken cancellationToken)
    {
        ArgumentNullException.ThrowIfNull(db);
        return await db.Bylines.AnyAsync(cancellationToken).ConfigureAwait(false)
            || await db.AuditEntries.AnyAsync(e => e.RecordType == RecordType, cancellationToken).ConfigureAwait(false);
    }

    public void Apply(IAppDbContext db)
    {
        ArgumentNullException.ThrowIfNull(db);
        var now = time.GetUtcNow();
        foreach (var (id, name, bio) in Starting)
        {
            db.Bylines.Add(Byline.Create(id, name, bio, null, now));
        }
    }
}
