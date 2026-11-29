using ChristianFitness.Domain.Events;

namespace ChristianFitness.Application.Events;

/// <summary>
/// What members need about another organizer's event (L2-082 AC1; ADR 0120): its sign-up page, the
/// page its facts came from and the price the organizer publishes, none when they publish none.
/// </summary>
public sealed record ExternalEventDto(string SignUpUrl, string SourceUrl, string? Price)
{
    /// <summary>None for an event Christian Fitness takes registrations for.</summary>
    public static ExternalEventDto? Of(Event e)
    {
        ArgumentNullException.ThrowIfNull(e);
        return e.SignUpUrl is { } signUp && e.SourceUrl is { } source ? new(signUp, source, e.ExternalPrice) : null;
    }
}
