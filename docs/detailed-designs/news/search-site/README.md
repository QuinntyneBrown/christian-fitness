# Search the site

## Overview

Visitors and members search the community's stories and topics from the front page, a topic page or
a story, without leaving the page (`L1-024`; mocks `docs/mocks/pages/landing/search*.html` and
`pages/topic-landing/member-search.html`). The search button of the topic row
(`navigate-topics`) opens a panel under it. This search is separate from the search of events
(`events/browse-events`, `L2-075`). It is **designed, not yet built**.
[ADR 0126](../../../adr/0126-topics-replace-sections-and-site-search.md) records the decisions.

- **search panel** — area under the topic row that holds the field, the status line and the results
- **disclosure** — control that shows and hides content in place, without a modal dialog
- **status line** — one line that names what shows, read out by assistive technology
- **matching topic** — topic whose name contains the text typed
- **stale result** — answer to text that is no longer in the field

## Description

### Story search read

- **`PublicStoriesController`** — gains `GET /api/public/story-search?q=`, an absolute route as
  Most read has, so no story slug can hide it. It is anonymous, held to `public-reads`, and sends
  **`SearchStoriesQuery`** (new).
- **`SearchStoriesValidator`** (new) — text longer than 100 characters, measured after trimming as
  the directory's search is, is refused 400 `validation_failed` with the field code
  `search_too_long`. The code is not `query_too_long`, which `ProblemCodes` would make the
  problem's top code.
- **`SearchStoriesHandler`** (new) — reads `PublishedStories.At(db, now)`, so a draft, in-review,
  scheduled or unpublished story cannot match (`L2-090` AC10). Blank text answers the four newest.
  Otherwise a story matches when its headline, summary or byline name contains the text, without
  regard to case; the six newest matches are answered. Accents are not folded. It has no search
  index and records nothing about the search.
- **`StorySearchDto`** (new) — `stories`, each `slug`, `topic` and `headline`. No field names a
  member or a way to reach one.

### Counting against the limit

`public-reads` today gives a signed-in caller no limiter. The search endpoint also carries
**`CountsSignedInCallers`** (new endpoint metadata). The policy reads it and, for such an
endpoint, partitions every caller by client address, with a session or without. The partition key
is the same, so searches and anonymous reads from one address share one window of 120 a minute
(`L2-034` AC4, `L2-090` AC12). A signed-in caller's other reads stay uncounted
(`security/limit-request-rates`).

### Member web app

- **`cf-search-panel`** (new, `components/src/search-panel/`, block `search-panel`) — a search
  landmark named "Site" with an input labelled "Search Christian Fitness", placeholder "Search
  stories and topics", `maxlength` 100; then matching topics, the status line and the results.
  Inputs: text, matching topics, stories and the phase. Outputs: `textChange`, `retry`, `close`
  and `navigate`. Everything is rendered as text. The library's `SearchField` is not used: its
  Escape clears the field, and here Escape closes the panel.
- **Disclosure** — the topic row's button is named "Search", then "Close search", with
  `aria-expanded` and `aria-controls`. Opening moves focus to the field. "Close search", or Escape
  in the panel or on the button, closes it and returns focus to the button. The page behind stays
  usable. The panel is deferred, so its code loads when first opened. It scrolls inside itself when
  taller than the window, and its targets are at least 44 px tall.
- **`StorySearchState` / `STORY_SEARCH_STATE`** (new, contract and token in the domain library) —
  the logic, with its own unit tests on a fake clock. It holds the text and one of the phases
  below, and offers `type(text)`, `retry()` and `dispose()`. `TopicFrame` provides it, so it ends
  with the page.
- **`StorySearchApi` / `STORY_SEARCH`** (new, `api` library) — `search(text)`;
  **`HttpStorySearchService`** implements it.
- **Matching topics** — `matchTopics(text)` (domain `news/topics.ts`) answers at most four topics
  whose name contains the trimmed text, without regard to case, in the catalogue's order. It needs
  no request. They show with the results they belong to, above the stories.

| Phase     | Status line or message | Shows |
| --------- | ---------------------- | ----- |
| Latest    | "Latest stories"       | The four newest stories, for blank text |
| Searching | "Searching…"           | A spinner; the field stays editable |
| Results   | "Stories"              | Matching topics, then at most six stories |
| No match  | "No stories match “<text>”" | Matching topics, if any |
| Failed    | "Search didn't work." and "Your words are still here. Check your connection, then try again." | "Try again" (`cf-inline-message`); the text stays |

Each result is a link showing the story's topic name and title. With no matching topic there is no
"Matching topics" list. The status line is a live region that stays in the document, so it is read
without focus moving.

### Typing and stale results

A change of text waits 300 ms, as the Directory's search does, then asks. The state uses its own
timer, because `debounceTime` would add to the initial bundle (as Events' search found). A new
change cancels the timer and unsubscribes the request in flight, and each answer is applied only
when its text is still the text in the field. Closing the panel or leaving the page disposes the
timer and the request.

### Privacy

Search text travels only in the query string. Telemetry drops query strings
(`TelemetryRedactionProcessor`), the member server's access log records the path without them, and
no log line holds the text. The app does not put it in the address bar or in storage.

### Open questions

- **Server errors and offline.** The app's interceptors open the server-error screen for a 5xx
  answer to any read, and the offline screen when a read fails while the browser is offline
  (`L2-043` AC4, AC9). Either replaces the page, and the text with it. As designed, "Search didn't
  work." covers the rate limit, other refusals and a dropped connection that the browser has not
  reported. `L2-090` AC9 says "the search fails" without an exception, so whether search should
  opt out of those two screens is `<TO SUPPLY>`.

## Requirements

The feature realizes the following level-2 (L2) requirements. The specification states its
requirements as acceptance criteria; the text below condenses those criteria faithfully.

| L2 ID    | Refines (L1) | Requirement |
| -------- | ------------ | ----------- |
| `L2-090` | `L1-024`     | "Search" shall open a panel under the masthead with a focused field labelled "Search Christian Fitness" (placeholder "Search stories and topics"), the button then named "Close search" with `aria-expanded`; "Close search" or Escape shall close it and return focus. Blank text shall show "Latest stories" above the four newest published stories. Text shall show at most four topics whose name contains it, without regard to case, in catalogue order, as "Matching topics", then under "Stories" at most six published stories whose title, summary or author contains it, newest first, each a link with main topic and title. With no story it shall read "No stories match “<text>”", matching topics still shown. Newer results shall replace older ones, stale ones shall not show, and the status line shall be announced without moving focus. While waiting it shall show "Searching…" with the field usable. A failure, the rate limit included, shall show "Search didn't work." with its text and "Try again", keeping the text. Unpublished stories shall never be results, and results shall carry nothing that identifies or reaches a member. Text over 100 characters shall be refused 400 `validation_failed`. Searches, with or without an account, shall need none and count toward `public-reads`. Text shall never render as HTML; the panel shall work by touch and keyboard with targets at least 44 px tall, scroll inside itself, and not overflow down to 320 px. |
| `L2-034` | `L1-013`     | Searches, with or without an account, shall count with anonymous story, topic, directory and feed reads from one client IP in the `public-reads` sliding window of 120 requests a minute with 6 segments (AC4); past the limit a covered read shall be refused 429 ProblemDetails, code `too_many_requests`, with `Retry-After` (AC5). |

## Diagrams

### System context

Visitors and members search stories and topics.

![C4 system context for searching the site](diagrams/c4-context.png)

### Containers

The Member web app matches topics itself and asks the API for stories.

![C4 container view for searching the site](diagrams/c4-container.png)

### Components

The panel draws what `StorySearchState` holds; the API sends one query per request.

![C4 component view for searching the site](diagrams/c4-component.png)

### Class structure

The state depends on the search contract, not on HTTP.

![Class diagram for searching the site](diagrams/class.png)

### Behaviour — open search

Opening shows the latest stories and moves focus to the field.

![Sequence diagram for opening search](diagrams/sequence-open-search.png)

### Behaviour — type and search

Only the answer to the text still in the field is shown.

![Sequence diagram for typing and searching](diagrams/sequence-type-search.png)

### Behaviour — a search that fails

The text stays, and "Try again" asks again.

![Sequence diagram for a failed search](diagrams/sequence-search-failed.png)
