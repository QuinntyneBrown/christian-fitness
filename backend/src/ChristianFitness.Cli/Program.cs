using System.Globalization;
using ChristianFitness.Application.Email;
using ChristianFitness.Application.Legal;
using ChristianFitness.Domain.Legal;
using ChristianFitness.Infrastructure.Email;
using ChristianFitness.Application.Abstractions;
using ChristianFitness.Application.Admin;
using ChristianFitness.Application.Content;
using ChristianFitness.Application.Seeding;
using ChristianFitness.Infrastructure;
using ChristianFitness.Infrastructure.Persistence;
using Microsoft.EntityFrameworkCore;
using Microsoft.Extensions.Configuration;
using Microsoft.Extensions.DependencyInjection;
using Microsoft.Extensions.Hosting;
using Microsoft.Extensions.Logging;

// cf: the Christian Fitness CLI. The API never migrates on startup (L2-041 AC1); a release runs
// `cf migrate`, then `cf seed`, then `cf embed`, then starts the API. Settings: docs/operations/settings.md.
const string Usage = """
    Usage: cf <command>

      announce-legal-change <privacy|terms> <yyyy-mm-dd>  Deliver a service notice to every member.
      migrate           Apply the pending database migrations.
      seed              Insert the seed data that is missing, remove the mock bylines once and import the
                        shipped content that is missing; a second run changes nothing. Sends no email.
      embed             Make the search embedding of every published story, event and listing that has
                        none or whose text changed; a second run makes none. Never fails the release.

    Settings (environment variables): ConnectionStrings__Default; for embed also
    Search__Embeddings__Endpoint, Search__Embeddings__Deployment and Search__Embeddings__ApiKey; for seed also
    Seed__AdminEmail (the first Admin's Google Workspace account; without it no
    Admin is made and the rest is seeded) and optionally Seed__AdminName; Seed__DirectorySamples=true adds the sample directory listings.
    """;

var command = args.FirstOrDefault();
var announce = command == "announce-legal-change";
var version = default(DateOnly);
if ((announce && (args.Length != 3 || args[1] is not ("privacy" or "terms") ||
    !DateOnly.TryParseExact(args[2], "yyyy-MM-dd", CultureInfo.InvariantCulture, DateTimeStyles.None, out version))) ||
    command is not ("migrate" or "seed" or "embed" or "announce-legal-change"))
{
    await Console.Error.WriteLineAsync(Usage).ConfigureAwait(false);
    return 1;
}

var commandArguments = announce ? 3 : 1;
var builder = Host.CreateApplicationBuilder(args[commandArguments..]);
builder.Logging.AddFilter("Microsoft.EntityFrameworkCore", LogLevel.Warning);

if (string.IsNullOrWhiteSpace(builder.Configuration.GetConnectionString("Default")))
{
    await Console.Error.WriteLineAsync("Missing setting: ConnectionStrings__Default").ConfigureAwait(false);
    return 2;
}

builder.Services.AddInfrastructure(builder.Configuration);

if (command == "seed")
{
    var seed = builder.Configuration.GetSection("Seed");
    var staff = new StaffSeedOptions(seed["AdminEmail"]!, seed["AdminName"]);
    var missing = staff.MissingSettings().ToList();
    if (missing.Count > 0)
    {
        // Staff Google sign-in may not be set up yet; that must not stop a release (ADR 0111).
        await Console.Error.WriteLineAsync($"Skipped the first Admin; missing setting: {string.Join(", ", missing)}").ConfigureAwait(false);
    }

    builder.Services.AddSingleton(staff);
    builder.Services.AddScoped<ISeed, StaffAccountSeed>();
    // The Christian Fitness account suggestion outcomes and claim links come from (ADR 0065, ADR 0090).
    builder.Services.AddScoped<ISeed, SystemAccountSeed>();
    // The starting bylines, once per deployment (L2-077 AC2; ADR 0094).
    builder.Services.AddScoped<ISeed, BylineSeed>();

    // The team listing always; the mocks' sample listings and their connections only on a
    // demonstration system (ADR 0082, ADR 0087).
    var samples = builder.Configuration.GetValue<bool>("Seed:DirectorySamples");
    var listings = samples
        ? [DirectoryListingSeed.Team, .. DirectoryListingSeed.Samples]
        : new[] { DirectoryListingSeed.Team };
    foreach (var listing in listings)
    {
        builder.Services.AddScoped<ISeed>(services => new DirectoryListingSeed(listing, services.GetRequiredService<TimeProvider>()));
    }

    foreach (var connection in samples ? ListingConnectionSeed.Samples : [])
    {
        builder.Services.AddScoped<ISeed>(_ => new ListingConnectionSeed(connection));
    }

    builder.Services.AddScoped<SeedRunner>();
}

if (announce)
{
    builder.Services.AddEmail(builder.Configuration, isDevelopment: false);
    // A short-lived command must await SMTP delivery, not leave messages in the API's queue.
    builder.Services.AddSingleton<IEmailSender>(sp => sp.GetRequiredService<SmtpEmailTransport>());
    builder.Services.AddSingleton(TimeProvider.System);
    builder.Services.AddSingleton(LegalDocuments.Published);
    builder.Services.AddScoped<LegalAnnouncement>();
}

using var host = builder.Build();
await using var scope = host.Services.CreateAsyncScope();

if (announce)
{
    try
    {
        var sent = await scope.ServiceProvider.GetRequiredService<LegalAnnouncement>()
            .SendAsync(args[1], version, CancellationToken.None).ConfigureAwait(false);
        Console.WriteLine($"Service notices sent: {sent}.");
    }
    catch (Exception failure) when (failure is not OperationCanceledException)
    {
        // Mail exceptions can include a recipient or SMTP credentials.
        await Console.Error.WriteLineAsync("Legal announcement failed. Check the schedule and mail configuration.").ConfigureAwait(false);
        return 3;
    }
}
else if (command == "embed")
{
    // Every published item without a current embedding gets one; a second run makes none (L2-091 AC6).
    // Azure OpenAI missing or failing does not fail the release: the publishing clock catches up (ADR 0127).
    var indexer = scope.ServiceProvider.GetRequiredService<ChristianFitness.Application.Search.SearchIndexer>();
    var made = 0;
    while (true)
    {
        var result = await indexer.EmbedPendingAsync(32, CancellationToken.None).ConfigureAwait(false);
        made += result.Made;
        if (!result.Configured)
        {
            Console.WriteLine($"Embedded: none; Azure OpenAI is not configured, {result.Pending} item(s) wait for it.");
            break;
        }

        if (result.Failed)
        {
            Console.WriteLine($"Embedded: {made}; Azure OpenAI unavailable, {result.Pending} item(s) left for the publishing clock.");
            break;
        }

        if (result.Pending == 0)
        {
            Console.WriteLine($"Embedded: {made} item(s); none pending.");
            break;
        }
    }
}
else if (command == "migrate")
{
    var db = scope.ServiceProvider.GetRequiredService<AppDbContext>();
    var pending = (await db.Database.GetPendingMigrationsAsync().ConfigureAwait(false)).ToList();
    await db.Database.MigrateAsync().ConfigureAwait(false);
    Console.WriteLine($"Migrated: {pending.Count} migration(s) applied.");
}
else
{
    var applied = await scope.ServiceProvider.GetRequiredService<SeedRunner>().RunAsync(CancellationToken.None).ConfigureAwait(false);
    Console.WriteLine($"Seeded: {applied} change(s).");

    // The made-up records an earlier release seeded, then the shipped content (ADR 0119, ADR 0123).
    var services = scope.ServiceProvider;
    var context = services.GetRequiredService<IAppDbContext>();
    var clock = services.GetRequiredService<TimeProvider>();
    var cleaned = await new MockContentCleanup(context, clock).RunAsync(CancellationToken.None).ConfigureAwait(false);
    Console.WriteLine($"Mock records removed: {cleaned}.");
    var report = await new ContentImporter(context, clock, services.GetRequiredService<IImageStore>())
        .RunAsync(ContentSet.Shipped(), CancellationToken.None).ConfigureAwait(false);
    Console.WriteLine($"Content imported: {report.Added} piece(s); left out: {report.Skipped.Count}.");
    foreach (var skip in report.Skipped)
    {
        Console.WriteLine($"  left out {skip.Key}: {skip.Reason}");
    }
}

return 0;
