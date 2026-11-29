# 0120. Other organizers' events

## Status

Accepted, 29 November 2026. Builds `L2-082` (journey 37).

## Context

An event meant one that Christian Fitness takes registrations for, with our price, capacity and
group chat. Listing someone else's event that way would let a member "register" and believe they
hold a place with the organizer, and would show a price and capacity nobody published.

## Decision

- An `Event` with a `SignUpUrl` is another organizer's. It also keeps its `SourceUrl` and the
  organizer's published `ExternalPrice` text, none when they publish none. Its host is the
  organizer's directory listing.
- Registration is refused with `external_event` (409). With no registration there is no place,
  attendee or group chat.
- Event detail, the member list and Home serve `external: { signUpUrl, sourceUrl, price }`.
- The required `PriceCents` and `Capacity` hold 0 and the maximum and are never shown.
- Community Pick and the newsletter neither offer nor accept these events.
- Only standalone events can be another organizer's; a series cannot.

## Alternatives

A separate entity would have duplicated browsing, search, filters, Home and the listing profile.
Nullable price and capacity would have touched every consumer for values that are never shown.

## Consequences and open questions

The admin event list still shows these events with "0 / 10,000" going, and the editor does not
show their source or sign-up link. Staff can cancel or edit them. The admin change is deferred
because staff cannot sign in to production yet.
