using ChristianFitness.Application.Abstractions;
using ChristianFitness.Application.Directory;
using ChristianFitness.Application.Directory.Review;
using ChristianFitness.Application.Events;
using ChristianFitness.Application.News;
using ChristianFitness.Application.Seeding;
using ChristianFitness.Application.Services;
using ChristianFitness.Domain.Audit;
using ChristianFitness.Domain.Content;
using ChristianFitness.Domain.Directory;
using ChristianFitness.Domain.Events;
using ChristianFitness.Domain.Members;
using ChristianFitness.Domain.News;
using ChristianFitness.Domain.Services;
using FluentValidation;
using Microsoft.EntityFrameworkCore;

namespace ChristianFitness.Application.Content;

/// <summary>A piece the import left out and why: its key and a rule's code, never its words.</summary>
public sealed record ContentSkip(string Key, string Reason);

/// <summary>What one run added, and what it left out.</summary>
public sealed record ContentImportReport(int Added, IReadOnlyList<ContentSkip> Skipped);

/// <summary>
/// Brings the shipped content into the store (L2-084; ADR 0119). Each piece passes the same
/// validator the staff editor uses, and is saved with its <see cref="ImportedContent"/> record and
/// its audit entry in one save. A piece already recorded is never read again, so nothing staff did
/// to it is undone. An invalid piece, or an event that has started, is reported and left out without
/// stopping the rest. It sends nothing: it takes no mail sender and raises no notification.
/// </summary>
public sealed class ContentImporter(IAppDbContext db, TimeProvider time, IImageStore images)
{
    public async Task<ContentImportReport> RunAsync(ContentSet content, CancellationToken cancellationToken)
    {
        ArgumentNullException.ThrowIfNull(content);
        var run = new Run(await db.ImportedContent.Select(c => c.Key).ToListAsync(cancellationToken).ConfigureAwait(false));

        foreach (var listing in content.Listings)
        {
            await AddAsync(run, $"listing:{listing.Key}", () => ListingAsync(listing, cancellationToken), cancellationToken).ConfigureAwait(false);
        }

        foreach (var item in content.Events)
        {
            await AddAsync(run, $"event:{item.Key}", () => EventAsync(item, cancellationToken), cancellationToken).ConfigureAwait(false);
        }

        foreach (var professional in content.Professionals)
        {
            await AddAsync(run, $"professional:{professional.Key}", () => ProfessionalAsync(professional, cancellationToken), cancellationToken).ConfigureAwait(false);
        }

        // Oldest first, a second apart, so the front page orders them as the file does.
        var first = time.GetUtcNow().AddSeconds(-content.Stories.Count);
        for (var index = 0; index < content.Stories.Count; index++)
        {
            var story = content.Stories[index];
            var publishedAt = first.AddSeconds(index);
            await AddAsync(run, $"story:{story.Key}", () => StoryAsync(story, publishedAt, cancellationToken), cancellationToken).ConfigureAwait(false);
        }

        return new ContentImportReport(run.Added, run.Skipped);
    }

    private async Task AddAsync(Run run, string key, Func<Task<string?>> add, CancellationToken cancellationToken)
    {
        if (!run.Known.Add(key))
        {
            return;
        }

        // A piece answers why it is left out, having added nothing, or adds its records for this save.
        if (await add().ConfigureAwait(false) is { } reason)
        {
            run.Skipped.Add(new ContentSkip(key, reason));
            return;
        }

        db.ImportedContent.Add(ImportedContent.Of(key, time.GetUtcNow()));
        await db.SaveChangesAsync(cancellationToken).ConfigureAwait(false);
        run.Added++;
    }

    private async Task<string?> ListingAsync(ContentListing item, CancellationToken cancellationToken)
    {
        var command = new UpdateDirectoryListingCommand(
            Guid.Empty, item.Name, item.Kind, item.Area, item.Tagline, item.Description, item.WebsiteUrl, null, item.Focus, null);
        if (await RefusalAsync(new UpdateDirectoryListingValidator(images), command, cancellationToken).ConfigureAwait(false) is { } refusal)
        {
            return refusal;
        }

        if (!IsSource(item.SourceUrl))
        {
            return "source_invalid";
        }

        var kind = ListingKinds.KindOf(item.Kind)!.Value;
        var nameKey = SearchFold.Of(item.Name.Trim());
        if (await db.DirectoryListings.AnyAsync(l => l.NameKey == nameKey && l.Kind == kind, cancellationToken).ConfigureAwait(false))
        {
            return "already_listed";
        }

        var now = time.GetUtcNow();
        // Verified means a public page confirmed it exists (L2-081 AC3; ADR 0122).
        var listing = DirectoryListing.CreateDraft(
            ContentSet.IdOf($"listing:{item.Key}"), kind, item.Name, item.Tagline, item.Area, item.Focus, now, item.Description, item.WebsiteUrl, isVerified: true);
        listing.ConfirmedBy(item.SourceUrl);
        listing.Publish(now);
        db.DirectoryListings.Add(listing);
        Audit("listing.imported", ListedListing.RecordType, listing.Id);
        return null;
    }

    private async Task<string?> EventAsync(ContentEvent item, CancellationToken cancellationToken)
    {
        var command = new CreateEventCommand
        {
            Title = item.Title,
            Category = item.Category,
            Date = item.Date,
            StartTime = item.StartTime,
            Place = item.Place,
            Area = item.Area,
            PriceCents = 0,
            Capacity = Event.CapacityMax,
            Summary = item.Summary,
            SuggestionArea = item.SuggestionArea,
            HostListingId = ContentSet.IdOf($"listing:{item.HostKey}"),
        };
        if (await RefusalAsync(new CreateEventValidator(time, images, db), command, cancellationToken).ConfigureAwait(false) is { } refusal)
        {
            return refusal;
        }

        if (!IsSource(item.SourceUrl) || !IsSource(item.SignUpUrl))
        {
            return "source_invalid";
        }

        if ((item.Price?.Trim().Length ?? 0) > Event.ExternalPriceMaxLength)
        {
            return "external_price_too_long";
        }

        var now = time.GetUtcNow();
        var added = Event.CreateDraft(
            item.Title, EventNames.CategoryOf(item.Category)!.Value, EventSchedule.StartOf(command.ParsedDate()!.Value, command.ParsedStartTime()!.Value),
            item.Place, item.Area, 0, Event.CapacityMax, item.Summary, now);
        added.HostedBy(command.HostListingId!.Value);
        added.SuggestIn(item.SuggestionArea);
        added.ListFrom(item.SourceUrl, item.SignUpUrl, item.Price);
        added.Publish(now);
        db.Events.Add(added);
        Audit("event.imported", nameof(Event), added.Id);
        return null;
    }

    private async Task<string?> ProfessionalAsync(ContentProfessional item, CancellationToken cancellationToken)
    {
        var command = new UpdateListingCommand
        {
            Name = item.Name,
            Role = item.Role,
            Category = item.Category,
            Where = item.Where,
            Price = item.Price,
            Credentials = item.Credentials,
            About = item.About,
            ContactUrl = item.WebsiteUrl,
        };
        if (await RefusalAsync(new UpdateListingValidator(), command, cancellationToken).ConfigureAwait(false) is { } refusal)
        {
            return refusal;
        }

        if (!IsSource(item.SourceUrl) || !IsSource(item.WebsiteUrl))
        {
            return "source_invalid";
        }

        ListServicesRules.TryCategory(item.Category, out var category);
        var listing = ServiceListing.FromPublicSource(
            ContentSet.IdOf($"professional:{item.Key}"), item.Name, item.Role, category, item.Credentials, item.Where, item.Price, item.About,
            item.WebsiteUrl, item.SourceUrl, time.GetUtcNow());
        db.ServiceListings.Add(listing);
        if (item.ListingKey is { } listingKey)
        {
            var listingId = ContentSet.IdOf($"listing:{listingKey}");
            var entry = await db.DirectoryListings.SingleOrDefaultAsync(l => l.Id == listingId, cancellationToken).ConfigureAwait(false);
            entry?.OfferServices(listing.Id);
        }

        Audit("service_listing.imported", UpdateListingHandler.RecordType, listing.Id);
        return null;
    }

    private async Task<string?> StoryAsync(ContentStory item, DateTimeOffset publishedAt, CancellationToken cancellationToken)
    {
        var command = new PublishStoryCommand
        {
            Version = 1,
            Headline = item.Headline,
            Summary = item.Summary,
            Text = item.Text,
            Section = item.Section,
            Placement = item.Placement,
            BylineId = BylineSeed.TeamBylineId,
            Slug = item.Slug,
        };
        if (item.ImageKey is { } imageKey)
        {
            // Only an image this release carries: it needs no copy in the app's storage (ADR 0125).
            if (ShippedImages.SizeOf(imageKey) is not { } size)
            {
                return StoryRules.ImageInvalid;
            }

            command.Image = new StoryImageBody { Key = imageKey, Crop = new StoryCropBody { Width = size.Width, Height = size.Height } };
        }

        if (await RefusalAsync(new PublishStoryValidator(db, images), command, cancellationToken).ConfigureAwait(false) is { } refusal)
        {
            return refusal;
        }

        if (!IsSource(item.SourceUrl) || !item.Text.Contains($"]({item.SourceUrl})", StringComparison.Ordinal))
        {
            return "source_invalid";
        }

        var content = command.ToContent();
        // There is one Lead story. A featured piece takes it, once, as it is added; otherwise one
        // already there keeps its place.
        if (content.Placement == StoryPlacement.Lead)
        {
            var leads = await db.Stories.Where(s => s.Placement == StoryPlacement.Lead && s.Status == StoryStatus.Published)
                .ToListAsync(cancellationToken).ConfigureAwait(false);
            if (item.Featured)
            {
                leads.ForEach(lead => lead.GiveUpLead());
            }
            else if (leads.Count > 0)
            {
                content = content with { Placement = StoryPlacement.Top };
            }
        }

        var story = Story.Create(content, publishedAt);
        story.Publish(publishedAt);
        db.Stories.Add(story);
        Audit(StoryActions.PublishedAction, StoryActions.RecordType, story.Id);
        return null;
    }

    private void Audit(string action, string recordType, Guid id) =>
        db.AuditEntries.Add(AuditEntry.Record(SystemMembers.ChristianFitnessId, action, recordType, id, time.GetUtcNow()));

    private static async Task<string?> RefusalAsync<T>(IValidator<T> validator, T command, CancellationToken cancellationToken)
    {
        var result = await validator.ValidateAsync(command, cancellationToken).ConfigureAwait(false);
        return result.IsValid ? null : result.Errors[0].ErrorCode;
    }

    /// <summary>A public page: an absolute https address with a host and no credentials, short enough to keep.</summary>
    private static bool IsSource(string? url) =>
        url is { Length: > 0 and <= Event.SourceUrlMaxLength }
        && Uri.TryCreate(url, UriKind.Absolute, out var uri) && uri.Scheme == Uri.UriSchemeHttps && uri.Host.Length > 0 && uri.UserInfo.Length == 0;

    private sealed class Run(IEnumerable<string> known)
    {
        public HashSet<string> Known { get; } = new(known, StringComparer.Ordinal);

        public List<ContentSkip> Skipped { get; } = [];

        public int Added { get; set; }
    }
}
