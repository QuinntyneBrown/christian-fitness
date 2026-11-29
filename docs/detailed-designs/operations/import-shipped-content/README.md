# Import shipped content

## Overview

A release carries sourced content (events, directory listings, Services professionals and stories)
and `cf seed` brings it into the store (`L2-081` to `L2-085`; ADR 0119 to ADR 0123). There is no
screen and no endpoint. The sources and checks are in
[the research log](../../../content/research-log.md); how to add or correct a piece is in
[the content guide](../../../content/README.md).

- **piece** — one shipped event, listing, professional or story, with a stable key and a source URL
- **recorded** — its key is in `ImportedContent`, so the import never reads it again

## Description

- **`ContentSet`** — the four JSON files in `ChristianFitness.Application/Content/Data`, built into the assembly. Record ids derive from the keys.
- **`MockContentCleanup`** — removes the four made-up bylines once (`L2-085` AC2). One that a story runs under, or that someone rewrote, stays.
- **`ContentImporter`** — adds listings, then events (their host must be a published listing), then professionals (an optional directory entry is linked), then stories (oldest first, a second apart; a second Lead joins the top stories).
- **Rules** — each piece passes the staff editor's validator. A source must be an `https` address without credentials, at most 500 characters; a story's text must link to it; a listing must not repeat a name and kind.
- **One save per piece** — the record, the key and the audit entry (actor: the Christian Fitness system account; `listing.imported`, `event.imported`, `service_listing.imported`, `story.published`) are saved together, so a failure leaves no half piece.
- **Never undone** — a recorded key is skipped, whatever staff did to the record. Editing a shipped file does not change an imported piece.
- **Left out** — an invalid piece or a started event is printed as `left out <key>: <code>`, not recorded, and tried again next time. The command exits 0.
- **Quiet** — no mail sender is used, no notification is raised and `IncludeInWeekly` is false.

## Class diagram

![Class structure](diagrams/class.png)

## Sequence

![cf seed imports the shipped content](diagrams/sequence-import.png)

## Security and privacy

Only public business details are shipped: no home address, private phone or email address. Source
and sign-up addresses become links only when they are `https`. All text is rendered as text.

## Open questions

- The admin app does not show an event's source or sign-up link, or a professional's source (ADR 0120).
- Staff sign-in is not set up in production, so a correction or removal there needs a release or the database (ADR 0121).

## Featured story and shipped images

`L2-086`, [ADR 0125](../../../adr/0125-ship-the-featured-story-image-with-the-release.md). A story in
`stories.json` may name an `imageKey` held under `Content/Images`; the importer shows the whole image,
which is already cut to 16:9. `ShippedImages` reads it from the assembly, and
`FileSystemImageStore` answers it when its directory has no file by that key. A `featured` story
calls `Story.GiveUpLead` on the published Lead as it is added.
