# Write, review and publish a story

## Overview

Admins write the community's stories in the Admin web app under any byline (writers have no
accounts and there is no writer role), hand them on for review, and publish them at once or at a chosen time; a published story can be updated or unpublished (`L1-022`). What an
Admin publishes here is what the public reads on the landing page (`L2-001`), on the story page
(`news/read-story`), in the RSS feeds (`news/publish-rss-feeds`) and in the next issue of the
Weekly (`build-and-schedule-newsletter`).

- **topic** — one of the 24 subjects a story is filed under (`news/file-stories-by-topic`)
- **main topic** — here, the one topic an Admin chooses as the story's main one; it gives the story its label
- **story status** — one of Draft, In review, Scheduled and Published (`L2-068`)
- **byline** — name a story runs under, chosen from a list Admins manage (`L2-077`); not an account
- **Publishing panel** — side panel of the editor: when, front-page placement, the Weekly, the topics, byline, what the story points to, and its link
- **front-page placement** — where a published story sits on the landing page: Lead story, Top headlines or The latest
- **autosave** — save of a Draft or In review story 2 seconds after the Admin stops typing
- **version** — number the server increases on each save, used to refuse a save over a version the Admin has not seen
- **scheduled time** — date and time in `America/Toronto` at which a Scheduled story publishes itself

The built editor files a story in one of six sections. A main topic and up to two more replace it;
that change is **designed, not yet built** ([ADR 0126](../../../adr/0126-topics-replace-sections-and-site-search.md)).

The editor is a screen of its own, not a drawer (`docs/mocks/README.md`, "Story editor"; mock
`docs/mocks/pages/admin-story-editor/`, states `new`, `draft`, `default` (in review), `saving`,
`failed`, `invalid`, `invalid-topic`, `scheduled`, `published`, `approved`, `loading` and `error`). Its bar shows a
way back to Stories, the status, when the story was last saved, Preview and the actions its status
allows.

| Status    | Actions in the bar                                         |
| --------- | ---------------------------------------------------------- |
| Draft     | Send for review; Publish now, or Schedule with a time      |
| In review | Back to draft; Approve & publish, or Approve & schedule    |
| Scheduled | Unschedule; Publish now                                    |
| Published | Unpublish; Update                                          |

## Description

### Admin web app

- **`StoryEditorPage`** — routed page at `stories/new` and `stories/:id` in `projects/admin`,
  loaded with `loadComponent` under the staff shell. Its `providers` bind
  `ADMIN_STORIES_SERVICE` to `HttpAdminStoriesService`, `TOASTS_SERVICE` to `ToastStore` and a
  `StoryEditorStore`. It renders the mock's `editor` block (`editor__bar`, `editor__grid`,
  `editor__image`, `editor__writing`, `editor__side`); there is no writer's note (`L2-069` AC3).
  Every part is the components library's:
  `Button` (bar actions, `aria-busy` while one runs), `Badge` for the status, `Textarea` for
  Headline, Summary and Story, each with a visible label (`L2-069` AC1), `RadioGroup` for When with
  `TextField` date and time, `Select` for front page, the three topics, byline and "Points readers to",
  `Checkbox` "Include in the Weekly" with the next issue's number and date, `TextField` with the
  `/stories/` prefix for the link, `Alert` above the story, and `ToastRegion`. The panel's note
  names the feeds the story goes to: All stories, then the feed of each chosen topic and of its
  main topic, in the catalogue's order ("Goes to the All stories, Nutrition and Fasting RSS feeds
  when published."). With no topic chosen it reads "Goes to the All stories RSS feed when
  published, and to its topics’ feeds once chosen." A 404 `not_found` shows the admin not-found page; loading shows skeletons; another
  failure shows "This story didn't load" with Try again and Stories (`L2-069` AC15).
- **Topic fields** — a required `Select` "Main topic", with "Choose a topic" until one is chosen,
  then a `fieldset` "Also in (optional)" with two selects, "Second topic" and "Third topic", their
  labels visually hidden, each starting at "None". All three list the 24 topics in the catalogue's
  order, grouped under the seven main topics (`optgroup`), so no more than three can be chosen.
  `Select` gains option groups for this. Choosing one topic twice is not prevented by the
  controls; the API refuses it and the editor marks the field. Autosave sends `topic` and
  `moreTopics`.
- **`StoryEditorStore`** — signal store in the `domain` library, on the page's `providers`: the
  fields, status, version, `savedAt` and a state (`idle`, `saving`, `acting`, `failed`,
  `invalid`, `conflict`). For Draft and In review it saves 2,000 ms after the last edit and
  restarts the pause on each keystroke; for Scheduled and Published nothing saves until an action
  is pressed (`L2-069` AC11). A failed save keeps the fields and sets `failed`; a 409
  `story_changed` sets `conflict`, which offers to load the newer version and keeps what was typed
  until the Admin chooses (`L2-069` AC12). `fieldCodes` from a refusal mark each field
  `aria-invalid` and fill the alert, which takes focus (`L2-069` AC7). Its timer ends with the page.
  Unit tests advance a fake clock.
- **`storyActions(status, hasScheduledTime)`** — pure helper in the `domain` library answering the
  table above; the primary action reads "Schedule" or "Approve & schedule" when a date and time are
  chosen (`L2-069` AC2, AC3).
- **`StoryPreviewPage`** — routed page at `stories/:id/preview` in `projects/admin`, opened by
  Preview in a new tab. It reads `GET /api/admin/stories/{id}/preview` and renders the components
  library's `StoryArticle` (`news/read-story`), so an Admin sees the story as readers will,
  whatever its status (`L2-069` AC13). The member app cannot show a draft: it serves published
  stories only and holds no staff session (ADR 0047 keeps the two apps on separate origins).
  It is drawn as `docs/mocks/pages/admin-story-preview/` in states `default`, `loading` and
  `error`: a warning `banner` above the story reads "Preview · <status>. Only Admins can see this
  page. Readers see the story once it is published." with "Close preview" back to the editor, and
  the failure state offers Try again and "Back to the editor". The editor's Preview is an `<a>`
  with `target="_blank"` and `rel="noopener"` and a visually hidden "(opens in a new tab)"; it is
  `disabled` while the editor saves and on a new story. A Moderator is refused 403 `forbidden_role`
  and sees Admins only; an unknown id shows the admin not-found page. Nothing on the page is
  indexed: it sends `X-Robots-Tag: noindex`.
- **`AdminStoriesApi` / `ADMIN_STORIES_SERVICE`** — contract and token in the `api` library:
  `list` (`manage-stories`), `get`, `create`, `save`, `submit`, `returnToDraft`, `publish`,
  `schedule`, `update`, `unschedule`, `unpublish`, `uploadImage`, `preview` and `options` (the bylines, the published events
  and listings a story may point to, and the next issue's number and date).

### Christian Fitness API

- **`AdminStoriesController`** — under `api/admin/stories`; each action sends one MediatR request:
  `POST` (create a Draft), `GET {id}`, `PUT {id}` (save a Draft or a story In review),
  `POST {id}/submit`, `POST {id}/return-to-draft`, `POST {id}/publish`, `POST {id}/update`,
  `POST {id}/schedule`, `POST {id}/unschedule`, `POST {id}/unpublish`,
  `POST images`, `GET {id}/preview` and `GET options`. The `stories` segment maps to a new
  `StaffArea.Publishing` (with `newsletter`), which `StaffAccess` allows to Admins only; until it
  exists the segment falls to `StaffArea.Unlisted`, which refuses Moderators the same way
  (`L2-068` AC7; ADR 0020).
- **`Story`** — entity in `ChristianFitness.Domain/News` (fields in the class diagram). Its methods
  are the only way a status changes: `SendForReview`, `ReturnToDraft`, `Publish`, `Schedule`,
  `Unschedule`, `Unpublish`. A transition its status does not allow throws, and the handler refuses
  it with 409 `status_conflict` (existing code). `Version` is an EF Core concurrency token. `Edit`
  sets `EditedAt` and `ActivityAt`; every status change sets `ActivityAt`, which orders Stories.
- **`StoryFields`** / **`StoryFieldsValidator`** — the editor's fields, shared by
  `CreateStoryCommand`, `SaveStoryCommand` and `PublishStoryCommand` as `EventFields` is for events
  (ADR 0025). Lengths are `<TO SUPPLY>`. The slug, when given, holds only lowercase letters, digits
  and hyphens (`slug_invalid`) and is unique among stories and former slugs (`slug_taken`); when
  empty, `StorySlug.From(headline)` makes it, adding a number on a clash (`L2-069` AC8).
- **Topic rules** — `StoryFields` carries `Topic` and `MoreTopics` in place of `Section`.
  `StoryFieldsValidator` refuses `topic_invalid`, `topic_limit` and `topic_repeated`, so a save
  with such topics stores nothing (`L2-087` AC3; `news/file-stories-by-topic`). The publish
  toast names the main topic's feed ("It is on the front page and in the Fasting feed.").
  Publishing, updating and unpublishing evict the feeds of the story's topics and their main
  topics (`news/publish-rss-feeds`).
- **`SaveStoryCommand`** / handler — refuses a `Version` other than the stored one with 409
  `story_changed` (`L2-069` AC12), else applies `Edit`; a Scheduled or Published story is 409
  `status_conflict`. A slug changed on a story that has been published keeps the earlier slug in
  the story's `FormerSlugs`, which no other story may take (`L2-069` AC8; `L2-061` AC8; ADR 0097).
- **`UpdateStoryCommand`** with **`UpdateStoryValidator`** — Update on a Published story: the
  same version check and the same rules as Publish, then `UpdatePublished`, live at once
  (`L2-069` AC5). Audited `story.updated`.
- **`PublishStoryCommand`** with **`PublishStoryValidator`** — saves the fields, then requires a
  headline, text, main topic and byline, else 400 `validation_failed` with `fieldCodes`
  `headline_required`, `text_required`, `topic_required` or `byline_required`, publishing
  nothing (`L2-069` AC7), and calls `Publish(now)` on a Draft, a story In review or a Scheduled
  story (Publish now, `L2-069` AC4).
- **`ScheduleStoryCommand`** with **`ScheduleStoryValidator`** — the same fields and rules plus
  `publishDate` (`yyyy-MM-dd`) and `publishTime` (`HH:mm`) in Toronto, turned into UTC with the
  existing `EventSchedule`; a missing one is `publish_date_required` or `publish_time_required`,
  and a time not after now (`TimeProvider`) is `publish_at_in_past` on `publishDate`. It calls
  `Schedule(at, admin, now)` on a Draft or a story In review (`L2-069` AC2–AC4; ADR 0104).
  Publishing or updating
  as Lead story makes it the front page's lead: every other Published Lead calls `GiveUpLead` and
  stays out as an ordinary story at its own publish time (`L2-069` AC6).
- **`SubmitStoryCommand`**, **`ReturnStoryToDraftCommand`**, **`UnscheduleStoryCommand`**,
  **`UnpublishStoryCommand`** — one status change each. Unpublish makes the story a Draft, so the
  landing page, the feeds and `/stories/<slug>` stop showing it at once (`L2-069` AC5).
- **Audit** — each status command is an `IAuditableCommand`: `story.submitted`,
  `story.returned_to_draft`, `story.published`, `story.updated`, `story.scheduled`,
  `story.unscheduled` and `story.unpublished`, recorded by `AuditTrail` with the Admin and the story's id in the same unit
  of work (`L2-069` AC14; ADR 0023).
- **`UploadStoryImageCommand`** / handler — the event image rules reused: `ImageKeys.Detect` reads
  the type from the first bytes, at most 5 MB, stored through `IImageStore`; a new
  `ImageKeys.SizeOf` reads the size from the JPEG, PNG or WebP header, and under 1,600 px is
  refused with `fieldCodes.image` = `image_invalid` (`L2-069` AC9). It answers 201 with
  `imageKey`, `width` and `height`. Audited as `story_image.uploaded`. A story may be published
  without an image. `GET /api/stories/images/{key}` serves the image to anyone (ADR 0097).
- **`PublishingClock`** — the shared API `BackgroundService` of
  [ADR 0069](../../../adr/0069-scheduled-work.md). Every 30 seconds, after taking the database
  lease, it sends **`PublishDueStoriesCommand`** in a new scope; its handler persists each due
  Scheduled story's Published status and audits `story.published` against the Admin who scheduled
  it. The lease is a `SchedulerLeases` row renewed each tick for 60 seconds (ADR 0104). Newsletter
  and daily maintenance jobs join it in their own journeys.
- **Effective story status** — with `TimeProvider`, every story read treats Scheduled with
  `PublishAt <= now` as Published even before the tick persists it. Landing, story, feed,
  newsletter selection and staff reads use the same rule, as do status-changing commands: a
  past-due story cannot be unscheduled. Reads do not write an audit entry (`L2-069` AC4).
- **`GetStoryPreviewQuery`** — answers the reader's `PublishedStoryDto` shape for any status, to
  Admins only.

### Bylines (`L2-077`)

Decided by the owner (2026-11-24): no new role. Admins write, review and publish under any byline;
writers get no accounts; the writer's note and "Request changes" do not exist, so "Back to draft"
returns an In review story to a Draft and tells no one. Moderators cannot open Stories (`L2-068`
AC7).

- **`BylinesPage`** — routed page at `stories/bylines` in `projects/admin`, with `loadComponent`
  and `providers` binding `ADMIN_BYLINES_SERVICE` to `HttpAdminBylinesService`. It is the mock
  `admin-bylines`: a table (name, short bio, stories using it) with Edit and Remove per row, and
  "Add byline". Add and Edit open the CDK Dialog `byline-editor` (name, short bio, optional photo
  through `FileField`); Remove opens `remove-byline`, which for a byline stories use says how many
  and offers only Close.
- **`ADMIN_BYLINES_SERVICE`** — contract in the `api` library: `list`, `create`, `update`, `remove`.
  `AdminStoriesApi.options` returns the same list for the editor's Byline `Select`.
- **`Byline`** — entity in `ChristianFitness.Domain/News`: `Id`, `Name`, `Bio`, `PhotoKey?`. A
  `Story` holds `BylineId`, so renaming a byline changes every story at once (`L2-077` AC5). The
  name is unique without regard to case.
- **Commands** — `AddBylineCommand`, `UpdateBylineCommand`, `RemoveBylineCommand`, each one MediatR
  request from `AdminBylinesController` under `api/admin/stories/bylines`, so `StaffAccess` refuses
  Moderators with `forbidden_role`. Refusals: 409 `byline_name_taken`; 409 `byline_in_use` when any
  story holds the byline (checked in the handler's unit of work, so a story that took it a moment
  ago is caught); 400 `validation_failed` with `fieldCodes` `name_required` and `bio_required`.
  Photos reuse `ImageKeys.Detect` and `IImageStore` (JPEG, PNG or WebP, at most 5 MB).
- **Seed** — the CLI's idempotent seed adds CF Team (ADR 0123), and only when no byline exists and no audit entry names a `Byline`, so it
  never restores one an Admin removed or overwrites one an Admin edited (`L2-077` AC2; ADR 0094).
- **Built in journey 21 (ADR 0094)** — `StaffArea.Publishing` for the `stories` segment; the
  Stories area in the Publish group, whose `/stories` redirects to Bylines until the Stories list
  exists; `api/admin/stories/bylines` with `GET`, `POST`, `PUT {id}`, `DELETE {id}` and
  `POST photos`; a name of at most 80 characters (`name_too_long`) and `bio_too_long`; a minimal
  `Story` (`Id`, `BylineId`, `Headline`, `CreatedAt`) whose byline is a restricted foreign key, so
  the count is real and no story loses its byline; the editor's field and `L2-077` AC5 and AC8
  come with the story editor.
- **Audit** — `byline.created`, `byline.updated`, `byline.removed` as `IAuditableCommand`s
  (`L2-019` AC3). No log, span or metric carries a bio.

### Open questions

- **Autosave and the `saving` mock.** The `saving` state makes every field read-only, which suits
  an action but not a save every 2 seconds while typing. The design keeps fields editable during
  autosave and uses the read-only state for actions.
- **Directory listings.** Directory listings do not exist in the code yet (see `news/read-story`).

### Decisions (issue 91, owner, 2026-11-24)

- **Audit of saves.** Only status changes, uploads and deletions are audited, not each autosave
  (`L2-069` AC14).
- **The previous lead.** Publishing a story as Lead turns the previous lead into an ordinary story
  at its original publish time; there is only one Lead (`L2-069` AC6).
- **Cropping to 16:9.** In the browser with the CDK-based crop dialog. The original is uploaded
  and the crop rectangle saved with the story; the server stores the original and readers draw
  the rectangle. No server image library (`L2-069` AC9). Until a mock draws the dialog, the editor
  takes the largest 16:9 rectangle at the image's centre (ADR 0097).
- **Body format.** A small Markdown subset: paragraphs, `>` quotes, `##`/`###` headings, bulleted
  and numbered lists, `https` links, emphasis and strong. Raw HTML is never rendered; one
  sanitising renderer serves Preview and the story page (`L2-069` AC10).
- **Next step card.** The editor gains an optional "Next step" text (80 characters at most) and a
  link (an internal route or `https`). With no text there is no card (`L2-069` AC1, `L2-061` AC4).
- **Preview.** `StoryPreviewPage` at `/stories/:id/preview` in the admin app reuses the story
  page's presentation components (`L2-069` AC13). Its mock is `admin-story-preview`.

## Requirements

The feature realizes the following level-2 (L2) requirement. Each L2 requirement refines a level-1
(L1) requirement, cited by identifier. The specification states its requirements as acceptance
criteria; the text below condenses those criteria faithfully.

| L2 ID    | Refines (L1) | Requirement |
| -------- | ------------ | ----------- |
| `L2-069` | `L1-022` | The story editor shall have a bar with a way back to Stories, the status, when last saved, Preview and the actions the status allows; the lead image; a labelled Headline, Summary and Story text; and Publishing: when (on publishing, or a date and time), front-page placement (Lead story, Top headlines, The latest), inclusion in the next Weekly named with its issue and date, a main topic and up to two more topics, byline (chosen from the bylines list), what it points to (nothing, a published event or a published listing) and its link under `/stories/`. A Draft's "Send for review" shall make it In review, and its primary action shall publish now or, with a date and time, read "Schedule" and make it Scheduled. A story In review shall show no writer's note; "Back to draft" shall make it a Draft and tell no one; "Approve & publish" (or "Approve & schedule") shall publish or schedule it. A Scheduled story shall be published within a minute of its time; before then "Unschedule" shall make it a Draft and "Publish now" publish it. A Published story's Update shall make changes live at once; "Unpublish" shall make it a Draft and remove it from the front page, the feeds and its address. A published story shall appear on the front page where placed, replacing the Lead story if it is the lead, in the All stories feed and the feeds of its topics and their main topics, and in the next issue if included, with a toast naming what happened. Publishing or scheduling with an empty headline or text, a missing main topic or byline, or a past time shall publish nothing, focus a message naming what is missing and mark the field. An empty link shall be made from the headline; a link shall hold only lowercase letters, digits and hyphens, be unique, and keep its earlier address working when changed after publishing. A lead image shall be a JPEG, PNG or WebP at least 1600 px wide and at most 5 MB, cropped to 16:9, with "Replace image"; a story may be published without one. A paragraph beginning with `>` shall be published as a pull quote, and the text shall be stored and rendered as text, never HTML. A Draft or In review story shall be saved 2 seconds after typing stops with the bar saying when; a Published or Scheduled story shall change only on Update or an action; a failed save shall say so above the story and keep the text. A save over an unseen version shall be refused with `story_changed`, offering to load the newer version without losing what was typed. Preview shall open the story as readers see it in a new tab, whatever its status, for Admins only. Each status change shall record an audit entry of who, which story and the change. An unknown story id shall show the admin not-found page; loading shall show skeletons; a failure shall offer Try again and a way back to Stories. |
| `L2-077` | `L1-022`     | Admins shall manage bylines under Stories → Bylines, listed by name with short bio and how many stories use each, with Add, Edit and Remove. The seed shall create the starting set once. A byline shall have a name (unique without regard to case, else `byline_name_taken`), a short bio of at most 200 characters and an optional photo. An edit shall show on every story using it. A byline no story uses shall be removable; one that stories use shall not (`byline_in_use`), and no story shall lose its byline. The editor's Byline field shall list them in name order. Moderators shall be refused with `forbidden_role`; each change shall be audited. |

## Diagrams

### System context

Admins write and publish stories in Christian Fitness; readers see only what is published.

![C4 system context for writing, reviewing and publishing a story](diagrams/c4-context.png)

### Containers

The Admin web app calls `api/admin/stories` with the staff session; the API stores stories and
images, and the Member web app reads what is published.

![C4 container view for writing, reviewing and publishing a story](diagrams/c4-container.png)

### Components

`StoryEditorPage` drives a `StoryEditorStore` and calls `ADMIN_STORIES_SERVICE`;
`AdminStoriesController` sends one command per action, and `PublishingClock` publishes Scheduled
stories when due.

![C4 component view for writing, reviewing and publishing a story](diagrams/c4-component.png)

### Class structure

`Story` owns its status transitions, pointer and version; the commands share `StoryFields`, and
each status command is auditable.

![Class diagram for writing, reviewing and publishing a story](diagrams/class.png)

### Behaviour — write and autosave

A Draft or In review story saves 2 seconds after typing stops; a stale version is refused with
`story_changed` and a failure keeps the text (`L2-069` AC8, AC11, AC12).

![Sequence diagram for writing and autosaving a story](diagrams/sequence-autosave.png)

### Behaviour — review, publish, schedule and unpublish

Each action sends one command; publishing validates the required fields, every status change is
audited, and a toast names the result (`L2-069` AC2–AC7, AC14).

![Sequence diagram for status actions on a story](diagrams/sequence-status-actions.png)

### Behaviour — publish a scheduled story

Reads show a due Scheduled story as Published; the leased `PublishingClock` persists the status
and audit entry on a tick (`L2-069` AC4, AC6).

![Sequence diagram for publishing a scheduled story](diagrams/sequence-scheduled-publish.png)

### Behaviour — add or replace the lead image

An image of the wrong type, over 5 MB or under 1,600 px wide is refused with `image_invalid`
(`L2-069` AC9).

![Sequence diagram for uploading a lead image](diagrams/sequence-upload-image.png)
