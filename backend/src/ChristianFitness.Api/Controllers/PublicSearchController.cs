using ChristianFitness.Api.Security;
using ChristianFitness.Application.Search;
using MediatR;
using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Mvc;
using Microsoft.AspNetCore.RateLimiting;

namespace ChristianFitness.Api.Controllers;

/// <summary>
/// Site search for anyone, with or without a session (L2-090, L2-091; ADR 0127): stories, events and
/// listings by meaning. Held to the public-reads limit.
/// </summary>
[ApiController]
[AllowAnonymous]
public sealed class PublicSearchController(ISender sender) : ControllerBase
{
    [HttpGet("/api/public/search")]
    [EnableRateLimiting(PublicReads.Policy)]
    [CountsSignedInCallers]
    public async Task<ActionResult<SiteSearchDto>> Search([FromQuery] string? q, CancellationToken cancellationToken) =>
        await sender.Send(new SearchSiteQuery(q), cancellationToken).ConfigureAwait(false);
}
