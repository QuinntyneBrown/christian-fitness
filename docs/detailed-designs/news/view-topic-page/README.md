# View a topic page

## Overview

A _topic page_ gathers the published stories of one topic at `/topics/<slug>`, for anyone, with or
without an account (`L1-024`; mock `docs/mocks/pages/topic-landing/`). The topic navigation leads
to it (`navigate-topics`), as do the front page's topic rows
(`member-access/view-landing-page`). Which stories a topic holds is decided by
`file-stories-by-topic`. The page is **designed, not yet built**.

- **topic head** — the page's top: the way up to a main topic, the name, the description and the tabs
- **topic tabs** — "All <main topic>" and each of its sub-topics, as links
- **lead** — the topic's newest story, shown large
- **river** — the rest of the topic's stories, under "More in <topic>", 12 at a time up to 60
- **borrowed stories** — up to four of the main topic's stories shown on a sub-topic with few of its own
- **Keep exploring** — list of the other main topics, shown when nothing else follows the lead

## Description

### Topic read

- **`PublicTopicsController`** (new) — `[AllowAnonymous]` under `api/public/topics`.
  `GET {slug}/stories?skip=` sends **`GetTopicStoriesQuery`** and is held to `public-reads`. The
  route is outside `api/public/stories`, so no story slug can hide it.
- **`GetTopicStoriesHandler`** (new) — reads `PublishedStories.InTopic(PublishedStories.At(db,
  now), slug)`, newest first, then by id. A slug that is not in the catalogue is refused with 404
  `not_found`. It reads cards through `FrontPageStories.ReadAsync`, which the front page uses.
- **`TopicStoriesDto`** (new) — `lead` (or none), `headlines` (at most three), `stories` (at most
  12), `more` and `fromParent` (at most four). Each is a `StorySummaryDto`, whose `section` becomes
  `topic`: the filed main topic's slug.

The lead is the topic's newest story and the headlines are the next three. Placement is a front
page rule (`L2-069` AC6) and plays no part here. The river starts at the fifth story, plus `skip`.
`skip` runs from 0 to 48, as the front page's does (ADR 0107), so a visit holds at most 60 river
stories; any other value is 400 `validation_failed` with `skip_invalid`.

`fromParent` is filled only for a sub-topic that holds fewer than four stories. It holds the main
topic's newest stories that the sub-topic does not hold, at most four. A story is therefore never
shown twice on the page.

### Member web app

- **`TopicPage`** (new, `pages/topic/`) — loaded with `loadComponent` at both `topics/:slug` routes
  and wrapped in `TopicFrame`. It looks the slug up in `topics.ts` first: an unknown slug shows the
  not-found view at its address with no topic request (`L2-089` AC10, `L2-043` AC1). A 404 from
  the API shows the same view. The page stays in place from one topic to the next, so it reads
  each new `slug`, cancels the request in flight and drops the earlier river. It sets the document
  title to the topic's name.
- **`StoriesApi`** — gains `topic(slug, skip)`; `HttpStoriesService` implements it.
- **`cf-topic-head`** (new, `components/src/topic-head/`, block `topic-head`) — the parent link on
  a sub-topic, the one `h1`, the description, and the tabs. The tabs are links in a `nav` named
  "<main topic> topics", the current one `aria-current="page"` and underlined, scrolling inside
  itself. A topic with no sub-topic, such as Pros, has the plain variant without tabs. All of it
  comes from the catalogue, so the head shows before and without the stories.
- **Stories** — `cf-story-lead`, `cf-headline-list` and `cf-river`, as on the front page. Each
  card shows its filed main topic's name. Titles, summaries and authors are rendered as text.
- **River** — "More stories" asks for the next 12 and appends them. `riverEndOf`, `RIVER_PAGE` and
  `RIVER_MAX` (domain `news/front-page.ts`) decide what ends it. Loading and failure read as on the
  front page (`L2-001` AC11). The capped line reads "That's the latest 60 stories."
- **From the main topic** — the heading "From <main topic>", the borrowed stories as a river, and
  "All <main topic>".
- **Keep exploring** — shown when the topic has neither a river nor borrowed stories. It lists the
  six other main topics with their descriptions; on a sub-topic, "other" excludes its own main
  topic. With no story at all, "Nothing in <topic> yet. Our editors are working on it." comes
  first. The list is page markup in `TopicPage`.
- **Beside the lower list** — for a visitor, `cf-join-card` with "Train with us", "Join for events,
  groups and pros who share your faith." and "Join free". The card's words become inputs, and it
  states no member count. For everyone, a "Follow <topic>" box: "New <topic in lower case> stories
  in your reader, or in Saturday’s Abundant Weekly.", with "Get the newsletter" to `/subscribe` and
  "RSS" to `/<slug>/feed`, a plain link that the browser follows to the server. Both show only
  when the topic has stories.

### States

| State   | What shows |
| ------- | ---------- |
| Loading | Navigation, topic head and tabs; skeletons for the stories; a status "Loading <topic> stories" |
| Failed  | "These stories didn't load", "We couldn't reach Christian Fitness. Check your connection and try again.", "Try again" and, for a visitor, "Latest stories" to `/` |
| Empty   | The "Nothing in <topic> yet" line and Keep exploring |

The head, popular topics, menu and search work in every state. The page bounds its river at 60 and
cancels its requests when it is destroyed. At XS the tabs scroll inside themselves and nothing
overflows at 320 px.

### Open questions

- **Server errors.** A 5xx answer to any read opens the server-error screen (`L2-043` AC4), as it
  does for the front page. "These stories didn't load" therefore covers the other failures. Whether
  `L2-089` AC9 is meant to cover a 5xx too is `<TO SUPPLY>`.
- **Preview metadata.** The server writes link-preview metadata for stories only (ADR 0073), and an
  unknown topic address is served with status 200. No requirement asks for more for topics.

## Requirements

The feature realizes the following level-2 (L2) requirement. The specification states its
requirements as acceptance criteria; the text below condenses those criteria faithfully.

| L2 ID    | Refines (L1) | Requirement |
| -------- | ------------ | ----------- |
| `L2-089` | `L1-024`     | `/topics/<slug>` shall show, with or without an account, the topic's name as the one `h1` and its description; on a sub-topic a link to its main topic above the name; and for a main topic with sub-topics, and for each of them, tabs "All <main topic>" and each sub-topic in a navigation "<main topic> topics" with the current one marked. The newest story shall lead with image, main topic, title, summary where it has one, author and age, up to three more following as headlines; every title shall lead to its story. With more than four, the rest shall follow under "More in <topic>", newest first, 12 at a time with "More stories", up to 60, loading and failure reading as on the front page, and "That's the latest 60 stories." at 60 with more to come. A sub-topic with fewer than four stories shall show up to four of its main topic's others under "From <main topic>" with "All <main topic>". A topic with neither, or with none, shall list the other main topics under "Keep exploring", first reading "Nothing in <topic> yet. Our editors are working on it." when it has no story. With stories, a visitor shall see the "Train with us" card with "Join free" and no member count, a member none, and anyone the "Follow <topic>" box with "Get the newsletter" and "RSS". Loading shall keep navigation and head, show skeletons and say "Loading <topic> stories". A failure shall show "These stories didn't load" with its text, "Try again" and, for a visitor, "Latest stories", the head, topics, menu and search still working. An unknown slug shall show the not-found view. Tabs shall scroll inside themselves, text shall never render as HTML, and nothing shall overflow down to 320 px. |

## Diagrams

### System context

Visitors and members read a topic's stories.

![C4 system context for viewing a topic page](diagrams/c4-context.png)

### Containers

The Member web app asks the API for one topic's stories; the API reads the database.

![C4 container view for viewing a topic page](diagrams/c4-container.png)

### Components

`TopicPage` calls `STORIES_SERVICE`; `PublicTopicsController` sends one query.

![C4 component view for viewing a topic page](diagrams/c4-component.png)

### Class structure

`TopicStoriesDto` holds the page's four groups of stories.

![Class diagram for viewing a topic page](diagrams/class.png)

### Behaviour — open a topic page

The head shows at once from the catalogue; the stories follow.

![Sequence diagram for opening a topic page](diagrams/sequence-open-topic.png)

### Behaviour — more stories

A failed page keeps the rows already shown.

![Sequence diagram for loading more topic stories](diagrams/sequence-more-stories.png)
