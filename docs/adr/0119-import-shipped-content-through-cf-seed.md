# 0119. Import shipped content through cf seed

## Status

Accepted, 29 November 2026. Builds `L2-084` (journey 37); follows
[ADR 0047](0047-continuous-deployment-to-azure-container-apps.md) and
[ADR 0111](0111-release-without-the-first-admin.md).

## Context

The production site needs real content. The admin APIs need a staff Google session, and the
deployment sets no `Google__*` settings, so staff cannot sign in there. No admin API creates a
directory listing at all. The release job already runs `cf migrate` and `cf seed` against the
production database on every release.

## Decision

- Content ships as JSON files built into `ChristianFitness.Application` (`Content/Data`), reviewed
  in pull requests like code. `cf seed` imports it after the seeds. No new endpoint, secret,
  setting or sign-in is added.
- `ContentImporter` checks each piece with the staff editor's own validator and builds it with the
  same domain methods. Each piece is saved with an `ImportedContent` record of its key and an audit
  entry by the system account, in one save.
- A recorded key is never read again. So the import never overwrites or restores what staff
  edited, unpublished, cancelled or removed. The price of this: **editing a shipped file does not
  change a piece already imported.** Corrections are made in the admin app, or by a new key.
- An invalid piece, or an event whose start has passed, is left out, named with its rule code and
  not recorded; the command still succeeds, so a release can never fail on a date.
- Record ids are derived from the keys, so links survive a new database.
- The importer takes no mail sender, raises no notification and leaves every story out of the
  weekly newsletter.

## Alternatives

- HTTP import endpoints: need a staff sign-in that production does not have, or a new shared key.
- SQL against the database: skips every rule and leaves no review or record.
- `ISeed` per item: the seed runner saves once for all, so one bad item would lose the rest.

## Consequences

Publishing new shipped content needs a release. A left-out piece is tried again on every release
(an expired event is named each time until it is removed from the file).
