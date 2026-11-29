# Site content

The production site's first content ships with the code and `cf seed` brings it in
([design](../detailed-designs/operations/import-shipped-content/README.md), ADR 0119). Every piece
has a public source. [Research log](research-log.md) · [release report](release-report.md).

## Files

In `backend/src/ChristianFitness.Application/Content/Data/`: `listings.json`, `events.json`,
`professionals.json`, `stories.json`. Each entry has a `key` that never changes and a `sourceUrl`.

## Rules

- Open the source yourself before adding or changing a piece. Never guess a fact or an address.
- Write in our own words, at most one short attributed quote, and no health advice the source does
  not give. A story links to its source in its text and runs under CF Team.
- Public business details only: no home address, private phone or email address.
- Do not call anyone Christian, vetted or checked unless their own page says so.
- No image without a licence that clearly allows it. None ships today.

## Adding a piece

Add it with a new key, run `dotnet test` (the shipped-content test checks every piece), and
release. The release's `cf seed` output names anything left out and why.

## Correcting or removing a piece

**Editing a file does not change a piece already imported.** The import records each key and never
reads it again, so it never undoes what staff did.

- With staff sign-in: edit, unpublish, cancel or remove it in the admin app. This is the normal way.
- Staff sign-in is not set up in production yet. Until it is, change the record in the database
  after confirming a restore point, and also fix or delete the entry in the file so that a new
  database does not get the old one back. Leave its `ImportedContent` row in place.

Owners ask for corrections and removals with "Send feedback" (kind Correction). Act on removal
requests promptly. No reply email is sent unless staff choose to reply.

## What goes stale

Events leave the upcoming list when they start. An imported event is skipped silently by later
releases. A shipped event that started before it was ever imported is named as left out
(`start_in_past`) on each release, and on every new deployment, until its entry is deleted from the
file. Prices, dates and
professionals' details change: re-check sources before relying on them. Nothing refreshes by itself.
