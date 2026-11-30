using ChristianFitness.Application.Abstractions;
using ChristianFitness.Application.Sessions.Google;
using ChristianFitness.Infrastructure.Health;
using ChristianFitness.Application.News;
using ChristianFitness.Infrastructure.Images;
using ChristianFitness.Infrastructure.News;
using ChristianFitness.Infrastructure.Persistence;
using ChristianFitness.Infrastructure.Registrations;
using ChristianFitness.Infrastructure.Security;
using ChristianFitness.Infrastructure.Security.Google;
using Microsoft.AspNetCore.Authentication.Cookies;
using Microsoft.AspNetCore.Authorization;
using Microsoft.EntityFrameworkCore;
using Microsoft.Extensions.Configuration;
using Microsoft.Extensions.DependencyInjection;
using Microsoft.Extensions.DependencyInjection.Extensions;

namespace ChristianFitness.Infrastructure;

public static class InfrastructureServiceCollectionExtensions
{
    /// <summary>
    /// The PostgreSQL database (ADR 0004), the password hasher, the clock, the registrations a profile
    /// lists (none until slice 6.1, ADR 0015) and the readiness check.
    /// Never migrates (L2-041 AC1): <c>cf migrate</c> does.
    /// </summary>
    public static IServiceCollection AddInfrastructure(this IServiceCollection services, IConfiguration configuration)
    {
        var connectionString = configuration.GetConnectionString("Default");
        services.AddDbContext<AppDbContext>(options => options.UseNpgsql(connectionString, npgsql => npgsql.UseVector()));
        services.AddScoped<IAppDbContext>(provider => provider.GetRequiredService<AppDbContext>());
        services.AddSingleton<IPasswordHasherService, IdentityPasswordHasher>();
        services.TryAddSingleton(TimeProvider.System);
        services.AddScoped<IRegistrationReader, DatabaseRegistrations>();
        services.AddImageStore();
        // Feedback screenshots, private to staff (ADR 0109).
        services.AddSingleton<IFeedbackScreenshotStore, FileSystemFeedbackScreenshotStore>();
        // Members' data archives, private to each member (ADR 0117).
        services.AddSingleton<IArchiveStore, FileSystemArchiveStore>();
        // The member app's shell for a story's address, read over loopback (ADR 0105).
        services.AddHttpClient(HttpStoryShell.ClientName, client => client.Timeout = TimeSpan.FromSeconds(5));
        services.AddSingleton<IStoryShell, HttpStoryShell>();
        // Site search by meaning: Azure OpenAI embeddings ranked with pgvector (ADR 0127).
        services.Configure<ChristianFitness.Application.Search.SearchOptions>(configuration.GetSection(ChristianFitness.Application.Search.SearchOptions.Section));
        services.Configure<Search.EmbeddingsOptions>(configuration.GetSection(Search.EmbeddingsOptions.Section));
        services.AddHttpClient(Search.AzureOpenAiEmbeddings.ClientName, client => client.Timeout = TimeSpan.FromSeconds(10));
        services.AddSingleton<ChristianFitness.Application.Search.IEmbeddings, Search.AzureOpenAiEmbeddings>();
        services.AddScoped<ChristianFitness.Application.Search.ISimilarSearch, Search.PgvectorSimilarSearch>();
        services.AddScoped<ChristianFitness.Application.Search.SearchIndexer>();
        services.AddHealthChecks().AddCheck<DatabaseHealthCheck>("database", tags: [HealthTags.Ready]);
        return services;
    }

    /// <summary>
    /// Signing a member in and out with the session cookie, and staff with the admin session cookie
    /// after the second step's cookie, keeping each session on the server, reading the signed-in
    /// member and the client address back, ending every session of a member, and deciding each staff
    /// area from the role in the database. Only the API, which configures the cookie schemes and the
    /// policies, adds these (ADR 0007, ADR 0009, ADR 0011, ADR 0012, ADR 0013, ADR 0014, ADR 0020).
    /// </summary>
    public static IServiceCollection AddSessions(this IServiceCollection services)
    {
        services.AddHttpContextAccessor();
        services.AddSingleton<ITicketStore, DatabaseTicketStore>();
        foreach (var scheme in new[] { SessionSchemes.Member, SessionSchemes.Staff })
        {
            services.AddOptions<CookieAuthenticationOptions>(scheme)
                .Configure<ITicketStore>((options, store) => options.SessionStore = store);
        }

        services.AddScoped<ISessionSignIn, CookieSessionSignIn>();
        services.AddScoped<IStaffSessionSignIn, CookieStaffSessionSignIn>();
        services.AddScoped<IGoogleStaffDomain, GoogleSettingsStaffDomain>();
        services.AddScoped<ISessionRevocation, DatabaseSessionRevocation>();
        services.AddScoped<ICurrentMember, HttpCurrentMember>();
        services.AddScoped<IClientAddress, HttpClientAddress>();
        services.AddScoped<IClientDevice, HttpClientDevice>();
        // Scoped: it reads the role through the request's IAppDbContext (ADR 0020).
        services.AddScoped<IAuthorizationHandler, StaffAreaAuthorizationHandler>();
        return services;
    }

    /// <summary>Where event, story and profile images are kept (ADR 0025).</summary>
    public static IServiceCollection AddImageStore(this IServiceCollection services) =>
        services.AddSingleton<IImageStore, FileSystemImageStore>();
}
