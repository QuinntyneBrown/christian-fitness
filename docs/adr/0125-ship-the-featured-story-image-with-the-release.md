# 0125. Ship the featured story's image with the release

Status: Accepted (29 November 2026)

## Context

The owner asked for one featured piece, with an image, at the top of the home page, from CF Team
(`L2-086`). Staff sign-in is not set up in production, so it must arrive by the release path. The
release job that runs `cf seed` mounts none of the app's storage: an image it saved would be lost.
The import also kept any Lead already published.

## Decision

- An image shipped with content lives under `Content/Images`, built into the application assembly and
  named by its image key. The image store serves it when its directory holds no file by that key.
  Nothing is copied, and no Azure resource changes.
- A shipped story marked `featured` takes the Lead as it is added; the earlier Lead moves to the
  latest stories. This happens once, because a known piece is never imported again (`L2-084` AC2).
- Only images whose licence allows reuse are shipped, and the story credits them.

The home page's layout does not change: the front page already shows its Lead with an image, as its
mock does, so no new mock state is needed.

## Alternatives

- **Mount the storage on the release job.** It changes Azure resources and `provision.sh`, and makes
  a release depend on writing files that the database then expects.
- **Upload through the admin app.** Staff sign-in is not set up in production.

## Consequences

- The assembly grows by each image (the first is 175 KB). Keep shipped images few and small.
- Deleting such a story's image does nothing to the shipped copy. Removing it needs a release.
- A later featured story would take the Lead from whatever holds it then, a staff choice included.
  Mark a story `featured` only when the owner asks for it.
