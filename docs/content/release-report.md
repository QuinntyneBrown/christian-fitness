# Release report: the site's first content

Journey 37, released 29 November 2026. All times are UTC.
[Content guide](README.md) · [research log](research-log.md)

## What is live

| What | Count |
| --- | --- |
| Directory listings added (besides the team's own) | 61 |
| Events, all run by other organizers | 36 |
| Services professionals | 26 |
| Stories, all under CF Team | 52 |

| Story section | Stories |
| --- | --- |
| Training (including fitness technology) | 12 |
| Nutrition | 11 |
| Pros | 9 |
| Faith & Body | 8 |
| Community | 6 |
| Events | 6 |

Events by kind: 19 runs and walks, 5 workouts, 5 retreats, 4 workshops (including one expo),
2 mobility and 1 basketball. Professionals: 6 Training, 5 each in Nutrition, Physio, Coaching and
Counselling. No section is empty. Basketball and mobility are thin.

## The release

| Time | Step |
| --- | --- |
| 14:12 | Before: revision `ca-christian-fitness--r68-625ad3b` healthy; no upcoming events |
| 14:16 | [Pull request 231](https://github.com/QuinntyneBrown/christian-fitness/pull/231) merged with CI green (`a8093eb`) |
| 14:23 | `cf seed`: 1 migration, 4 mock bylines removed, **175 pieces imported, 0 left out** |
| 14:25 | Deploy run again by hand: 0 migrations, **0 imported**, 0 removed |
| 14:32 | [Pull request 232](https://github.com/QuinntyneBrown/christian-fitness/pull/232) merged (`e7f6ea6`): the legal pages fix |
| 14:38 | Its release: 0 imported, 0 removed; revision `ca-christian-fitness--r71-e7f6ea6` healthy |

Pull request 231's description first gave 176 pieces and 53 stories, from a rehearsal made before
one story was rejected. It was corrected; 175 and 52 are right. A commit message in its history
still says 176.

## Production changes and how to undo them

- **Database:** migration `AddSourcedContent` (new columns and the `ImportedContent` table;
  `ServiceListings.ApplicationId` and `MemberId` became nullable); the 175 imported pieces with
  their audit entries; **removal of the four made-up bylines** (Naomi Clarke, Priya Raman, Marcus
  Bell, Pastor Ruth Adeyemi), none of which a story used.
- **Restore point:** `psql-christian-fitness` keeps 7 days of point-in-time backups (earliest
  available at release: 24 November 10:52). Restore to **29 November 14:12:26** for the state
  before this release. A restore makes a new server and loses later member activity, so prefer
  removing single pieces. It is available only while that time stays inside the 7 days. No restore
  was rehearsed.
- **App:** to go back, activate an earlier revision ([deployment](../operations/deployment.md)).
  The older code ran against a database without these columns; it has not been tried against the
  new one, and it cannot read a professional that has no member.
- **No** secret, DNS record, Azure resource, sign-in setting or `provision.sh` was changed. No
  member's account, message or registration was changed or deleted.

## No email was sent

- By design and test: the import takes no mail sender; a test imports with a confirmed newsletter
  subscriber and a follower, runs a scheduler tick, and finds no mail, notification or newsletter
  delivery. The same was true in the PostgreSQL rehearsal for notifications and deliveries.
- `cf announce-legal-change` was not run. No newsletter was scheduled or sent. No live form was
  submitted and no account was created.
- Production does have SMTP settings (Azure Communication Services). That service's metrics
  `ApiRequests` and `DeliveryStatusUpdate` show **nothing from 14:00 to 14:39**; both recorded
  activity on 24 November, so they do record. The API's logs since the merge had no line matching
  `smtp`, `SendIssue` or `email sent`. The service has no diagnostic logging, so per-message logs
  were not available.

## Live checks

Passed:

- Member app, admin app and a story's address answer 200.
- `/api/public/events/upcoming` lists the imported events, soonest first.
- The story API gives the lead story under CF Team with its source link.
- Feeds: All has its 30 newest, Events 6, Training 12, Nutrition 11, Faith & Body 8 (at
  `/faith-body/feed`) and Community 6, all by CF Team, with none of the removed names. Pros has no
  feed by design.
- `/privacy` and `/terms`, with and without a final slash, and both dated copies answer 200. The
  live scripts hold the corrected Terms and the new wording, and not the old claims.
- Each new revision logged one health-check failure while starting, then reported healthy. The
  same line appears at earlier releases, as does a `libgssapi_krb5` message from `cf`.

**Not checked live:** the signed-in screens (events list and detail, directory, Services, Home)
and the Pros section's page. Checking them needs an account, and making or removing one in
production could send email. Their evidence is the seed's "175 imported, 0 left out", the API
tests and the browser tests against fixtures. **Someone with an account should look at them.**

## Found and fixed during the release

`/privacy` and `/terms` answered 403 when opened directly. This predated the release: the web
server matched the folders holding the dated copies. Fixed in pull request 232. No CI test covers
the web server; the fix was checked with the real configuration in nginx.

## For the owner to decide

1. **Terms:** two false sentences about checking professionals were corrected in place, with no new
   version or notice, because no email could be sent ([ADR 0124](../adr/0124-correct-the-terms-in-place.md)).
   Confirm this, or publish a new version with notice.
2. **Privacy Policy:** it does not describe the business details now kept about listed non-members.
   It was not changed, since it promises 30 days' notice. Separately, its retention section still
   says there is no automatic account-erasure deadline, which account deletion (journey 36) appears
   to have made out of date (`L2-067` AC9). Both need attention.
3. **People listed did not ask to be.** Be ready to act on correction and removal requests. Their
   feedback does not say which entry they mean unless they name it.
4. **Staff sign-in is not set up in production,** so staff cannot yet read that feedback in the
   console, or edit or remove anything there. Setting up Google sign-in should come first. Until
   then a removal needs the database or a release ([content guide](README.md)).
5. **Titles not confirmed on a register:** dietitian, psychotherapist, social worker, kinesiologist
   and chiropractor titles rest on each practice's own pages. Six physiotherapists were confirmed.
6. **Verified** on an imported listing means only that public sources show it exists.

## What goes stale

- 1 and 2 December: the first events pass. By 17 December twelve events will have started.
- After 4, 5, 16 and 17 December, check the Fellowship walking group story, the Santa Shuffle story,
  The Stop story and the PORTICO pickleball listing.
- Later releases skip the imported events silently, started or not. A new, empty deployment would
  leave out the started ones as `start_in_past` and name them.
- Prices, schedules and practice details change without notice. Nothing refreshes by itself.

## Gaps and deferred

Gaps are listed in the [research log](research-log.md). Deferred: automatic feeds or scraping, a
separate Fitness Tech section, sending the newsletter, contacting listed organizations, and showing
source and sign-up links in the admin app (its event list also shows these events as "0 / 10,000"
going).
