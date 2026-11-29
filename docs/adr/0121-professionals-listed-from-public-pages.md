# 0121. Professionals listed from public pages

## Status

Accepted, 29 November 2026. Builds `L2-083` (journey 37). Amends the meaning of Services in
[ADR 0051](0051-browse-professionals.md); follows [ADR 0053](0053-message-or-contact.md) and
[ADR 0087](0087-listing-profile-connections-and-listing-messages.md).

## Context

Services meant professionals who applied and whom the team approved. The owner decided on
29 November 2026 that professionals whose practice information is public are listed too. They did
not apply and have no account.

## Decision

- `ServiceListing.ApplicationId` and `MemberId` are nullable. A listing from a public page has
  neither, keeps its `SourceUrl`, and must keep a contact link to the professional's own site.
- ADR 0053 already refuses message and booking for a listing with a contact link
  (`professional_not_linked`), so no new refusal is needed. The editor refuses to empty the link.
- The "Also in the directory" match by owner now requires an owner. Before, two ownerless records
  matched each other (`null == null`), so one professional could link another's listing.
- The site no longer says Services professionals are vetted or Christian.

## Consequences

These people did not ask to be listed. Only business details they publish are kept, each entry
names its source and offers a correction or removal route, and nothing claims a relationship.
Removal is by the Admin's Remove action, which the import never undoes; while staff sign-in is not
set up, it needs the database or a release.
