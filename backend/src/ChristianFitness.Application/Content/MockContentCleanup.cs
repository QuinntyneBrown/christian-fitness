using ChristianFitness.Application.Abstractions;
using ChristianFitness.Domain.Audit;
using ChristianFitness.Domain.Content;
using ChristianFitness.Domain.Members;
using ChristianFitness.Domain.News;
using Microsoft.EntityFrameworkCore;

namespace ChristianFitness.Application.Content;

/// <summary>
/// Removes, once, the made-up bylines an earlier release seeded from the mocks (L2-085; ADR 0123).
/// One a story runs under stays, and so does one whose name or bio someone has rewritten. It is
/// recorded like an imported piece, so a byline added back later is left alone.
/// </summary>
public sealed class MockContentCleanup(IAppDbContext db, TimeProvider time)
{
    private const string Key = "cleanup:mock-bylines";

    private static readonly (Guid Id, string Name, string Bio)[] Mocks =
    [
        (new Guid("0193a9c0-0000-7000-8000-0000000b7001"), "Naomi Clarke", "Writes about community, church sport and the people behind both."),
        (new Guid("0193a9c0-0000-7000-8000-0000000b7002"), "Priya Raman", "Nutrition writer and meal-prep volunteer in Mississauga."),
        (new Guid("0193a9c0-0000-7000-8000-0000000b7003"), "Marcus Bell", "Personal trainer who writes beginner guides and profiles of our professionals."),
        (new Guid("0193a9c0-0000-7000-8000-0000000b7004"), "Pastor Ruth Adeyemi", "Pastor and writer on faith, rest and the body."),
    ];

    /// <summary>Answers how many records were removed.</summary>
    public async Task<int> RunAsync(CancellationToken cancellationToken)
    {
        if (await db.ImportedContent.AnyAsync(c => c.Key == Key, cancellationToken).ConfigureAwait(false))
        {
            return 0;
        }

        var now = time.GetUtcNow();
        var ids = Mocks.Select(m => m.Id).ToList();
        var stored = await db.Bylines.Where(b => ids.Contains(b.Id)).ToListAsync(cancellationToken).ConfigureAwait(false);
        var used = await db.Stories.Where(s => s.BylineId != null && ids.Contains(s.BylineId.Value))
            .Select(s => s.BylineId!.Value).ToListAsync(cancellationToken).ConfigureAwait(false);
        var removed = stored
            .Where(b => !used.Contains(b.Id) && Mocks.Any(m => m.Id == b.Id && m.Name == b.Name && m.Bio == b.Bio))
            .ToList();
        foreach (var byline in removed)
        {
            db.Bylines.Remove(byline);
            db.AuditEntries.Add(AuditEntry.Record(SystemMembers.ChristianFitnessId, "byline.removed", nameof(Byline), byline.Id, now));
        }

        db.ImportedContent.Add(ImportedContent.Of(Key, now));
        await db.SaveChangesAsync(cancellationToken).ConfigureAwait(false);
        return removed.Count;
    }
}
