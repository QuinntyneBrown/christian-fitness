# View the landing page

## Overview

Christian Fitness is a Christian community for health in body and spirit in the Greater Toronto
Area. The _landing page_ is the public screen at `/`, the first screen a visitor sees. It is a news
front page: the community's latest stories, its upcoming events and its newsletter, with invitations
to join or sign in (`L1-001`, `L1-018`). It belongs to the member-access subsystem, which covers
everything a person does before and while signing in.

The page as journey 25 built it is organised by six sections. Topics replace them. The changes for
topics and search are **designed, not yet built**
([ADR 0126](../../../adr/0126-topics-replace-sections-and-site-search.md)): the topic navigation,
the topic labels, the topic rows, the removal of the section views and the new line at the river's
cap.

- **visitor** — person who opens the Member web app without a session
- **story** — article staff publish under topics, read at `/stories/<slug>` ([read a story](../../news/read-story/README.md))
- **topic** — one of the 24 subjects a story is filed under ([file stories by topic](../../news/file-stories-by-topic/README.md))
- **lead story** — newest published story, or the one placed as the Lead, shown first with its image and summary
- **headlines** — the four published stories shown beside the lead
- **river** — the remaining stories under "The latest", newest first
- **rail** — side column with the call to join, the upcoming events, the newsletter box and "Most read"
- **topic row** — here, the three newest stories of one main topic, below the river and the rail
- **topic menu** — list of every topic, a column at the left or a flyout ([navigate topics](../../news/navigate-topics/README.md))
- **most read** — the five stories read most in the last 7 days, numbered 1 to 5
- **upcoming event** — published event whose start time is later than the current time

A visitor sees the masthead with "Sign in", "Join free", the popular topics and search, and the
topic menu with "Latest stories" current. The page shows the lead story, the four headlines and the
river. The rail holds "Life to the full.", "Join the community", the next four upcoming events, the
newsletter box and "Most read". Below the river and the rail come the topic rows Training, Life
Stages and Faith & Body, above the John 10:10 verse and the footer. The stories and the events load
and fail independently. A signed-in member who opens `/` is sent to Home. The landing page is for
visitors and orders by date only; the area, follow and interest ordering is Home's (`L2-065` AC7;
ADR 0076). At viewport XS everything stacks in one column; at LG and wider the lead sits beside the
headlines and the river beside a rail that stays in view (`L2-002`).

## Description

The slice runs from the landing route to the stories and events tables. The mock is
`docs/mocks/pages/landing/` (states `default`, `loading`, `empty`, `error`, `events-error`,
`most-read-empty`, `most-read-failed`, `more-stories`, `more-stories-loading`,
`more-stories-failed`, `river-capped` and the four search states). Journey 25 built it; the
decisions the design left open are in [ADR 0107](../../../adr/0107-news-front-page.md). The story page, the newsletter and the feeds are designed in
[read a story](../../news/read-story/README.md),
[subscribe to the newsletter](../../news/subscribe-to-newsletter/README.md) and
[publish RSS feeds](../../news/publish-rss-feeds/README.md); this page only leads to them.

### Member web app

- **`LandingPage`** — routed page in `projects/web`, loaded with `loadComponent` at `/`, behind
  `redirectSignedInGuard`. Its `providers` bind `STORIES_SERVICE` and `PUBLIC_EVENTS_SERVICE`, so
  the clients and their requests live only while the page does. It reads no query parameter:
  `/?section=`, as in an old link, shows the front page and is not redirected (`L2-001` AC3). It
  holds three independent states as signals: the stories (loading, loaded, empty, failed, with More
  stories idle, loading or failed), the events (loading, loaded, empty, failed) and most read
  (hidden until it has stories). It is wrapped in `TopicFrame`
  ([navigate topics](../../news/navigate-topics/README.md)), which draws the masthead, the topic
  menu and search ([search the site](../../news/search-site/README.md)). Inside it the page
  renders, in order: the `top-stories` (`StoryLead` beside the `headline-list` of four
  `Headline`s) and the river under the ruled title "The latest"; the `rail`; the topic rows; the
  `verse`; `Footer`.
- **States** — loading shows `Skeleton` rows for the top stories, the river and the events (mock
  `loading`). No stories at all reads "No stories yet. Check back soon." under "The latest"
  (mock `empty`; `L2-001` AC4). The river grows 12 stories at a time with "More stories", keeps
  the stories shown when a page fails ("More stories didn't load. The ones above are still here."),
  and stops at 60 with "That's the latest 60 stories. Choose a topic to see older ones."
  (`riverEndOf`; ADR 0107; `L2-001` AC11). Stories that fail show the `InlineMessage`
  (`inline-error`) "Stories didn't load." with "Check your connection, then try again." and Try
  again, leaving the rail as it is (mock `error`); events that fail show "Upcoming events didn't
  load." with Try again in the rail's list, leaving the stories as they are (mock `events-error`)
  (`L2-001` AC7). Fewer than four events show only those, with no empty rows; none reads "No events
  posted yet. Check back soon." (`L2-001` AC6). "Most read" is hidden while it loads, when it is
  empty and when it fails (mocks `most-read-empty`, `most-read-failed`). Try again repeats only the
  request that failed.
- **Topic rows** — page markup (block `topic-row`) drawn from the front-page answer's `topicRows`:
  Training, Life Stages and Faith & Body, in that order. Each has its topic's name as a heading,
  "See all" to `/topics/<slug>` (with the topic's name in hidden text) and up to three cards with
  image, filed main topic, title, author and age. A row with no story is not drawn. No row shows
  while the stories load, after they fail or when there are none (`L2-001` AC12). A card may repeat
  a story shown higher up, because a row holds the topic's newest three.
- **`redirectSignedInGuard`** — `CanActivateFn` on `/`, unchanged. It reads `SESSION_SERVICE` and
  redirects a signed-in member to `/home`; any failure shows the page (`L2-001` AC8; ADR 0037).
- **`Masthead`** — presentation component in the components library under its design-system name
  (`components/src/masthead/`, block `masthead`, with `section-nav`): the lockup, "Sign in" (to
  `/sign-in`), "Join free" (to `/join`), the popular topics and the search button (`L2-001` AC1).
  [Navigate topics](../../news/navigate-topics/README.md) defines its inputs. It stays at the top
  while the page scrolls at every viewport; at XS the popular topics scroll sideways inside it, and
  search and "Join free" stay in it (`L2-002` AC1, AC3). The topic menu is a left column from
  1280 px and a flyout below it (`L2-002` AC4). The visitor story page moves from the top bar's
  `site` form to this masthead.
- **Story blocks** — presentation components in the components library under the design-system
  page `story` (`components/src/story/`): `StoryLead` (`cf-story-lead`, block `story-lead`: image,
  topic, title, summary, author and age), `HeadlineList` (`cf-headline-list`, blocks
  `headline-list` and `headline`: topic, title, author, age and image), `River` (`cf-river`,
  blocks `river` and `story-row`: the ruled title, then topic, age, title, author, image and the
  summary where there is one, with what ends the river projected after it) and `RankedList`
  (`cf-ranked-list`, block `ranked`, for "Most read": numbered 1 to 5, title only). Each takes a
  `NewsStoryView` and draws skeletons with `loading`.
  The topic is the catalogue name of the story's filed main topic (`L2-087` AC5), so
  `NewsStoryView.section` becomes `topic`. Each title is a link to `/stories/<slug>` (`L2-001`
  AC2). Titles, summaries and authors are
  rendered as text, never as HTML (`L2-001` AC10). How the page's blocks map to components follows
  the `story` design-system page; [read a story](../../news/read-story/README.md) adds `StoryCard`
  in the same folder.
- **`storyAge`** — pure helper in the `domain` library (`news/story-list.ts`), defined by
  [read a story](../../news/read-story/README.md): a publication instant and now to "2 hours ago",
  "Yesterday" or a date, in `America/Toronto`. The page passes it the clock it reads once per load.
- **Removed** — `newsSectionOf`, `NewsSection` and `NEWS_SECTIONS` (domain `news/front-page.ts`),
  with the section views and their empty message. `riverEndOf`, `RIVER_PAGE` and `RIVER_MAX` stay,
  and the topic page uses them too.
- **Rail** — the `rail` block (`aria-label="Join, events and newsletter"`), in the page template:
  - `JoinCard` (`cf-join-card`, in `components/src/newsletter-box/`), the design-system page
    `newsletter-box`'s block `join-card`: "Life to the
    full.", "A Christian community for health in body and spirit. Find events, train with
    friends, and meet professionals who share your faith." and "Join the community" leading to
    `/join` (`L2-001` AC5);
  - "Upcoming events" under a ruled title (`section-heading`), a `List` (`list-divided`) of up to
    four `EventRow`s (existing component, block `event-row`): month and day, title, and weekday,
    time and area, each leading to `/join`, since the events screen needs a session (ADR 0037).
    `eventCardViewOf` words the start in Toronto, and the row reads "Sat 6:45 AM · Waterfront";
  - `NewsletterBox` (`cf-newsletter-box`, design-system page `newsletter-box`): "The Abundant Weekly", "The week's
    stories and events in one email. Every Saturday, 7 AM.", the Email address field and
    "Subscribe free", and "Or follow by RSS". "Subscribe free" navigates to `/subscribe` with the
    typed email in navigation state; "Or follow by RSS" navigates to `/subscribe#rss`; the page
    sends nothing itself (`L2-057` AC1,
    [subscribe to the newsletter](../../news/subscribe-to-newsletter/README.md)). It sits between
    the upcoming events and "Most read" (journey 27, ADR 0110);
  - "Most read", the `ranked` list of five stories (`L2-001` AC5).
- **`Footer`** — existing component (block `site-footer`), gaining links to the newsletter's latest
  issue (`/newsletter`), the feeds (`/subscribe#rss`), Send feedback, the Privacy Policy
  (`/privacy`) and the Terms of Service (`/terms`) (`L2-001` AC9). The route of Send feedback is
  set by the feedback design (`L2-063`). Journey 25 keeps the Privacy Policy and Terms of Service
  links; journey 27 adds Newsletter (`/subscribe`, until the latest issue exists with journey 29)
  and RSS (`/subscribe#rss`). Journey 30 put Send feedback in the member footer only
  (ADR 0109), so the landing page's news footer has none yet.
- **Feed discovery** — the document head names the feeds with
  `<link rel="alternate" type="application/rss+xml">` (`L2-060` AC3), as
  [publish RSS feeds](../../news/publish-rss-feeds/README.md) defines them. The links sit in the
  member app's `index.html`, which nginx serves for `/`, so a feed reader that runs no script
  finds them.
- **Responsive layout** — the page stylesheet uses the design-system breakpoints. At XS the lead,
  the headlines, the river, the rail and the topic rows stack in that order with no horizontal
  overflow down to 320 px; at LG and
  wider the lead sits beside the four headlines and the river beside the rail, which is sticky
  while the stories scroll (`L2-002` AC1, AC2).
- **`StoriesApi` / `STORIES_SERVICE`** — the contract of [read a story](../../news/read-story/README.md)
  in the `api` library, with `frontPage(skip)`, answering `FrontPageDto`, and `mostRead()`,
  answering `StorySummaryDto[]`. `HttpStoriesService` implements both. `StorySummaryDto` carries
  `id`, `slug`, `topic` (a slug, or `null`), `headline`, `summary` (or `null`), `author`,
  `publishedAt` (UTC) and `image` (key and crop); `FrontPageDto` carries `lead` (or `null`),
  `headlines` (at most four), `latest` (at most 12), `more` and `topicRows`: each a `topic` slug
  and at most three stories.
- **`PublicEventsApi` / `PUBLIC_EVENTS_SERVICE`** — existing contract; `upcoming(take)` now asks
  for 4, and `LandingEventDto` gains `area`.
- **Removed** — `LandingProfessionals`, `LandingProfessionalsOnView`,
  `PUBLIC_PROFESSIONALS_SERVICE` and `HttpPublicProfessionalsService`, which served the old page's
  professionals section (ADR 0057, superseded by ADR 0107).

### Christian Fitness API

- **`PublicStoriesController`** — the `[AllowAnonymous]` controller of
  [read a story](../../news/read-story/README.md) under `api/public/stories`, gaining
  `GET /api/public/stories?skip=` (`ListFrontPageStoriesQuery`) and
  `GET /api/public/most-read-stories` (`ListMostReadStoriesQuery`), an address outside
  `api/public/stories/…` so that no story's link can hide it. Each action sends one request and
  is held to `public-reads`.
- **`ListFrontPageStoriesQuery` / `ListFrontPageStoriesHandler`** — reads the stories readers see
  now (`PublishedStories.At`: Published ones and Scheduled ones whose time has come, at that time),
  newest first, then `Id`. The lead is the story placed as the Lead, else the newest; the headlines
  are the stories placed in Top headlines, filled with the newest others up to four, newest first
  (`L2-069` AC6 with `L2-001` AC2; ADR 0107); the river is the rest. The river comes 12 at a time
  from `skip` (0 to 48), so it is bounded at 60, and `more` says whether older ones follow. With a
  `skip` of 0 it also fills `topicRows`: for Training, Life Stages and Faith & Body, the three
  newest of `PublishedStories.InTopic`, leaving out a topic with none. Later pages answer no rows.
  The `Section` parameter is removed. A `section` value an old client sends is ignored. A skip out
  of range is refused by `ListFrontPageStoriesValidator` with 400 `validation_failed`
  (`skip_invalid`). Drafts, stories in review, scheduled ones not yet due and unpublished stories
  never appear.
- **`ListMostReadStoriesQuery` / `ListMostReadStoriesHandler`** — sums each Published story's
  `StoryReadTally` rows for the last 7 Toronto days (`TimeProvider`) and answers the five highest,
  ties broken by the newer story, then the higher id (`L2-001` AC5; ADR 0107). The 7 days are the
  Toronto day six days ago to today; a story with no reads in them is not ranked.
- **`public-reads`** — the rate-limiter policy (`PublicReads`) of
  [read a story](../../news/read-story/README.md); both story reads are held to it.
- **Removed** — `PublicServicesController`'s `GET /api/public/services/featured` and
  `ListLandingProfessionalsQuery` (ADR 0057, superseded by ADR 0107).
- **`PublicEventsController`** — existing `[AllowAnonymous]` `GET /api/public/events/upcoming?take=`.
  `GetUpcomingEventsQuery.MaxTake` becomes 4 and `LandingEventDto` gains `Area`; the handler still
  reads Published events that start after `TimeProvider.GetUtcNow()`, soonest first (`L2-001` AC5,
  AC6). The answer carries no going count, capacity or member detail.
- **Telemetry and privacy** — each request is recorded as its route template, method and status;
  query values are never recorded. Nothing on the page identifies or reaches a member:
  bylines are the story's author line, and the answers carry no member id or contact detail
  (`L2-001` AC10).

### Open questions

None. Journey 25 settled the earlier ones in [ADR 0107](../../../adr/0107-news-front-page.md): the
old layout and the professionals parts are replaced and removed; the member count stays out until a
requirement states it; "Most read" is its own request, hidden when it is empty or fails; the river
grows 12 at a time to 60; and every title leads to its story. ADR 0126 replaces its sections.

## Requirements

The feature realizes the following level-2 (L2) requirements. Each L2 requirement refines a level-1
(L1) requirement, cited by identifier. The L2 specification states its requirements as acceptance
criteria; the text below condenses those criteria faithfully.

| L2 ID | Refines (L1) | Requirement |
|-------|--------------|-------------|
| `L2-001` | `L1-001`, `L1-018` | The landing page shall be a news front page: the topic navigation and search, the top stories, the latest stories, and a rail with the call to join, the next four events, the newsletter sign-up and the most-read stories, then three topic rows, above the John 10:10 verse. A visitor opening `/` shall see "Sign in", "Join free", the popular topics and search, with the topic menu available, "Latest stories" current (`aria-current="page"`) and every main topic closed. The newest story shall lead (image, main topic, title, summary, author, age), then four headlines (main topic, title, author, age, image), then the rest under "The latest", newest first (main topic, age, title, author, image, and summary where it has one); every title leads to its story page. An address with `?section=` shall show the front page without redirecting. No stories at all shall read "No stories yet. Check back soon." The rail shall hold "Life to the full.", "Join the community" leading to Join, "Upcoming events" with the next four published events in date order (date, title, weekday, time and area, each leading to Join), the newsletter box and "Most read", the five most-read stories of the last 7 days numbered 1 to 5. Fewer than four events shall show only those; none shall read "No events posted yet. Check back soon." Stories that fail shall show "Stories didn't load." with Try again, leaving the rail unaffected; events that fail shall show "Upcoming events didn't load." with Try again, leaving the stories unaffected. A signed-in member shall be redirected to Home. The footer shall link to the newsletter's latest issue, the RSS feeds, Send feedback, the Privacy Policy and the Terms of Service. Titles, summaries and authors shall be rendered as text, never HTML, and nothing on the page shall identify or reach a member. "More stories" shall add 12, loading and failure reading as specified, to at most 60, then "That's the latest 60 stories. Choose a topic to see older ones." Below the latest stories and the rail, the rows Training, Life Stages and Faith & Body shall each show up to the three newest stories of that main topic and "See all"; a row with no story, and every row while stories load, fail or are absent, shall not show. |
| `L2-002` | `L1-001` | At viewport XS the lead story, the headlines, the latest stories, the rail and the topic rows shall stack in one column in that order, the popular topics shall scroll sideways inside the masthead without the page scrolling sideways, search and "Join free" shall stay in the masthead, and no content shall overflow horizontally down to 320 px. At LG or wider the lead story shall sit beside the four headlines, and the latest stories beside the rail, which stays in view while the stories scroll. At any viewport the masthead with the popular topics and search shall stay at the top while the visitor scrolls. At 1280 px or wider the topic menu shall be a column at the left that stays in view under the masthead; narrower, it shall be reached from the Menu button. |

## Diagrams

### System context

A visitor reads the news front page of Christian Fitness over HTTPS without an account; staff
publish the stories and events it shows. The system exports telemetry to an OpenTelemetry
collector without personal data.

![C4 system context for view the landing page](diagrams/c4-context.png)

### Containers

The Member web app calls the Christian Fitness API for the front-page stories, the most-read
stories and the upcoming events; the API reads them from the Christian Fitness database. The
Christian Fitness CLI applies migrations and seed data; the API does not migrate on startup.

![C4 container view for view the landing page](diagrams/c4-container.png)

### Components

`LandingPage` composes the masthead, story, rail and footer components and reads two contracts;
in the API, `PublicStoriesController` and `PublicEventsController` each send one MediatR request
per action.

![C4 component view for view the landing page](diagrams/c4-component.png)

### Class structure

`LandingPage` depends on `StoriesApi` and `PublicEventsApi` and on the `riverEndOf` and
`storyAge` helpers; the handlers project `Story`, `StoryReadTally` and `Event` rows into
`FrontPageDto`, `StorySummaryDto` and `LandingEventDto`.

![Class diagram for view the landing page](diagrams/class-structure.png)

### Behaviour — open the landing page

The guard redirects a signed-in member to Home. Otherwise the page asks for the front page, with
its topic rows, the most-read stories and at most four upcoming events in parallel; each part
shows its rows, its empty message or its own failure with Try again, without affecting the others
(`L2-001` AC1–AC8).

![Sequence diagram for visitor opens the landing page](diagrams/sequence-view-landing.png)

### Behaviour — more stories

"More stories" asks for the next 12 and appends them; at 60 the capped line replaces the button
(`L2-001` AC11).

![Sequence diagram for visitor loads more stories](diagrams/sequence-more-stories.png)
