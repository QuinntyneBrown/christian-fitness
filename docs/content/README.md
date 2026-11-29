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

## The featured story

The home page's lead since 29 November 2026 is *Think it's too late to get stronger? What 126
studies of women found*, chosen for a Toronto Christian woman of 34 to 44 who cares about fitness.
It replaced the wind chill story as lead; that story stays published under Training.

- **Why this one:** it answers a question that matters at that age, with a 2026 source, and it is
  honest about its limits. "Most engaging" is an editorial judgement; no reader data supports it yet.
- **Source:** Isenmann and others, *Journal of Science and Medicine in Sport*,
  <https://doi.org/10.1016/j.jsams.2026.03.002>. Only the published abstract was read, through the
  Europe PMC API. The DOI link was checked to resolve to the publisher.
- **Not found:** a recent story about a Toronto Christian woman and fitness, in the searches made.
  No Toronto photo with a suitable licence turned up either.
- **Verse:** Proverbs 31:17, World English Bible (public domain).
- **Image:** [Woman in a gym sitting on the floor and doing dumbbell curls](https://commons.wikimedia.org/wiki/File:Woman_in_a_gym_sitting_on_the_floor_and_doing_dumbbell_curls.jpg)
  by Shixart1985, [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/), cropped to 16:9 and
  resized to 2400 by 1350. The licence covers copyright; no model release was checked, and the story
  says the woman pictured has no connection with the study or Christian Fitness.

To show an image with another shipped story, add the file under
`backend/src/ChristianFitness.Application/Content/Images`, named by a new image key, at least 1600
pixels wide, 16:9 and under 5 MB.
