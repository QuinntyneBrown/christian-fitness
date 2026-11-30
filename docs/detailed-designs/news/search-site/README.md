# Search the site

## Overview

Visitors and members search the community's stories, events, directory listings and topics from
the front page, a topic page or a story, without leaving the page (`L1-024`; mocks
`docs/mocks/pages/landing/search*.html` and `pages/topic-landing/member-search.html`). The search
button of the topic row (`navigate-topics`) opens a panel under it. Stories, events and listings
are found by meaning; topics are found by name. This search is separate from the search of events
on Events (`events/browse-events`, `L2-075`). It is **designed, not yet built**.
[ADR 0126](../../../adr/0126-topics-replace-sections-and-site-search.md) records the panel's
decisions. Its decision that search matches words without an index is superseded by
[ADR 0127](../../../adr/0127-search-by-meaning-with-azure-openai-and-pgvector.md).

- **search panel** — area under the topic row that holds the field, the status line and the results
- **disclosure** — control that shows and hides content in place, without a modal dialog
- **status line** — one line that names what shows, read out by assistive technology
- **matching topic** — topic whose name contains the text typed
- **embedding** — list of numbers a language model gives a text, placed so that texts close in
  meaning are close together
- **similarity** — how close two embeddings are, as the cosine of the angle between them
- **similarity floor** — the configured similarity below which an item is not a result
- **stale result** — answer to text that is no longer in the field

The embeddings of stories, events and listings are made and kept by
[index content by meaning](../index-content-by-meaning/README.md). This feature embeds the search
text and reads the closest items.

## Description

### Site search read

- **`PublicSearchController`** (new) — `GET /api/public/search?q=`, an absolute route outside
  `api/public/stories/{slug}`, so no story slug can hide it. It is anonymous, held to
  `public-reads` with `CountsSignedInCallers`, and sends **`SearchSiteQuery`** (new). It checks
  nothing itself.
- **`SearchSiteValidator`** (new) — text longer than 100 characters, measured after trimming, is
  refused 400 `validation_failed` with the field code `search_too_long` (`L2-090` AC11).
- **`SearchSiteHandler`** (new) — blank text answers the four newest published stories and no
  events or listings (`L2-090` AC3), with no embedding made. Otherwise it asks `IEmbeddings` for
  one embedding of the trimmed text (`L2-091` AC2), then asks `ISimilarSearch` for each kind: at
  most six stories, four events and four listings, closest first, each at or above the similarity
  floor (`L2-091` AC3). No word matching is used, even when the embedding fails (`L2-091` AC4).
- **`IEmbeddings`** (Application port; Infrastructure `AzureOpenAiEmbeddings`) — `EmbedAsync(text)`
  answers one embedding. A failure, refusal or timeout raises `EmbeddingsUnavailableException`.
  The handler turns it into 503 ProblemDetails with code `search_unavailable`, which the panel
  shows as a failed search. Shared with `index-content-by-meaning`.
- **`ISimilarSearch`** (Application port; Infrastructure `PgvectorSimilarSearch`) — for a kind,
  an embedding and a limit, answers the ids of the closest items with their similarity. It reads
  only rows whose item is visible to anyone: a published story (`PublishedStories.At`), a
  published event that has not started and is not cancelled, and a published directory listing
  (`L2-090` AC10). It uses the pgvector cosine distance operator over the HNSW index that
  `index-content-by-meaning` keeps. EF Core InMemory has no vector operators, so backend tests
  bind a fake that ranks by a supplied table.
- **`SiteSearchDto`** (new) — `stories` (`slug`, `topic`, `headline`), `events` (`id`, `title`,
  `startsAt`) and `listings` (`id`, `name`, `kind`). No field names a member or a way to reach one,
  and no similarity is sent.

### Settings

| Setting | Purpose |
| ------- | ------- |
| `Search:MinimumSimilarity` | The similarity floor, between 0 and 1 (`L2-091` AC3). Chosen against the shipped content: `<TO SUPPLY>`. |
| `Search:Embeddings:*` | Azure OpenAI endpoint, deployment and key (see `index-content-by-meaning`). |

Both are documented with the deployment in the same change (`AGENTS.md`).

### Counting against the limit

`public-reads` gives a signed-in caller no limiter. The search endpoint carries
**`CountsSignedInCallers`** (new endpoint metadata). The policy reads it and, for such an
endpoint, partitions every caller by client address, with a session or without, so searches and
anonymous reads from one address share one window of 120 a minute (`L2-034` AC4, `L2-090` AC12).
A refusal is 429 ProblemDetails, which the panel shows as a failed search.

### Member web app

- **`cf-search-panel`** (new, `components/src/search-panel/`, block `search-panel`) — a search
  landmark named "Site" with an input labelled "Search Christian Fitness", placeholder "Search
  stories, events and more", `maxlength` 100; then matching topics, the status line and the
  results under "Stories", "Events" and "Listings". Inputs: text, matching topics, results and the
  phase. Outputs: `textChange`, `retry`, `close` and `navigate`. Everything is rendered as text.
- **Results** — a story leads to its page and shows its main topic and title. An event shows its
  title and date; a listing its name and kind. For a visitor an event and a listing lead to Join,
  as the front page's events do (`L2-001` AC5); for a member, to `/events/<id>` and
  `/directory/<id>`. A kind with no result shows no list. Each kind sits under an `h2`
  (`search-panel__heading`) that names its list (mock `pages/landing/search-results`; a member's in
  `pages/topic-landing/member-search`). An event's kicker is its date, a listing's its kind.
- **Disclosure** — the topic row's button is named "Search", then "Close search", with
  `aria-expanded` and `aria-controls`. Opening moves focus to the field. "Close search", or Escape
  in the panel or on the button, closes it and returns focus to the button. The panel is deferred,
  so its code loads when first opened.
- **`SiteSearchState` / `SITE_SEARCH_STATE`** (new; contract and token in the api library, as every
  contract is; `SiteSearchStore` in the domain library) — the text and one of the phases below,
  with `type(text)`, `retry()` and `dispose()`. `TopicFrame` provides it, so it ends with the page.
- **`SiteSearchApi` / `SITE_SEARCH`** (new, api library) — `search(text)`;
  **`HttpSiteSearchService`** implements it.
- **Matching topics** — `matchTopics(text)` (domain `news/topics.ts`) answers at most four topics
  whose name contains the trimmed text, without regard to case, in the catalogue's order, with no
  request.

| Phase     | Status line or message | Shows |
| --------- | ---------------------- | ----- |
| Latest    | "Latest stories"       | The four newest stories, for blank text |
| Searching | "Searching…"           | A spinner; the field stays editable |
| Results   | "Results"              | Matching topics, then stories, events and listings |
| No match  | "Nothing matches “<text>”" | Matching topics, if any |
| Failed    | "Search didn't work." and "Your words are still here. Check your connection, then try again." | "Try again"; the text stays |

### Typing and stale results

A change of text waits 300 ms, then asks, with the state's own timer. A new change cancels the
timer and unsubscribes the request in flight, and an answer is applied only when its text is
still the text in the field. Each request that reaches the API makes one embedding, so the delay
also bounds the calls to Azure OpenAI. Closing the panel or leaving the page disposes the timer
and the request.

### Privacy

Search text travels only in the query string, and to Azure OpenAI only as the text to embed
(`L2-091` AC7). Telemetry drops query strings and request bodies, the outgoing call to Azure OpenAI
is recorded by its route template only, and no log line holds the text.

### Open questions

- **Server errors and offline.** The app's interceptors open the server-error screen for a 5xx
  answer to any read, which would replace the page on a 503 `search_unavailable`. Search
  therefore opts out of that interceptor for its own request, so the panel shows "Search didn't
  work." (`L2-091` AC4). Whether a read made while the browser reports offline should also stay in
  the panel is `<TO SUPPLY>`.
- **The similarity floor's value** — `<TO SUPPLY>`, chosen against the shipped content.

## Requirements

The feature realizes the following level-2 (L2) requirements. The specification states its
requirements as acceptance criteria; the text below condenses those criteria faithfully.

| L2 ID    | Refines (L1) | Requirement |
| -------- | ------------ | ----------- |
| `L2-090` | `L1-024`     | "Search" shall open a panel under the masthead with a focused field labelled "Search Christian Fitness" (placeholder "Search stories, events and more"), the button then named "Close search" with `aria-expanded`; "Close search" or Escape shall close it and return focus. Blank text shall show "Latest stories" above the four newest published stories. Text shall show at most four topics whose name contains it, in catalogue order, as "Matching topics", then "Stories" (at most six), "Events" (at most four published events not started) and "Listings" (at most four published listings), each closest in meaning first (`L2-091`). A story shall lead to its page with main topic and title; an event shall show its title and date and a listing its name and kind, leading a visitor to Join and a member to the event or listing; a kind with no result shall show no list. With nothing close enough it shall read "Nothing matches “<text>”", matching topics still shown. Newer results shall replace older ones, stale ones shall not show, and the status line shall be announced without moving focus. While waiting it shall show "Searching…" with the field usable. A failure, the rate limit included, shall show "Search didn't work." with its text and "Try again", keeping the text. Unpublished stories, events not published, started or cancelled, and unpublished listings shall never be results, and results shall carry nothing that identifies or reaches a member. Text over 100 characters shall be refused 400 `validation_failed`. Searches, with or without an account, shall count toward `public-reads`. Text shall never render as HTML; the panel shall work by touch and keyboard with targets at least 44 px tall, scroll inside itself, and not overflow down to 320 px. |
| `L2-091` | `L1-024`     | A search shall make one Azure OpenAI embedding of the trimmed text and answer, per kind, the items whose embeddings are closest, closest first, without matching words (AC2). An item below the configured similarity shall not be shown, the setting documented with the deployment (AC3). If Azure OpenAI fails, refuses or does not answer, the search shall read as failed and no word matching shall be used (AC4). Only search text and published content shall be sent to Azure OpenAI, nothing identifying a member, and no log, metric or span shall hold the search text (AC7). |
| `L2-034` | `L1-013`     | Searches, with or without an account, shall count with anonymous story, topic, directory and feed reads from one client IP in the `public-reads` sliding window of 120 requests a minute with 6 segments (AC4); past the limit a covered read shall be refused 429 ProblemDetails, code `too_many_requests`, with `Retry-After` (AC5). |

## Diagrams

### System context

Visitors and members search; Azure OpenAI turns the search text into an embedding.

![C4 system context for searching the site](diagrams/c4-context.png)

### Containers

The Member web app matches topics itself and asks the API for the rest. The API embeds the text
with Azure OpenAI and ranks with pgvector in PostgreSQL.

![C4 container view for searching the site](diagrams/c4-container.png)

### Components

The panel draws what `SiteSearchState` holds; the handler depends on two ports, not on Azure
OpenAI or pgvector.

![C4 component view for searching the site](diagrams/c4-component.png)

### Class structure

The state depends on the search contract, and the handler on `IEmbeddings` and `ISimilarSearch`.

![Class diagram for searching the site](diagrams/class.png)

### Behaviour — open search

Opening shows the latest stories and moves focus to the field. Blank text makes no embedding.

![Sequence diagram for opening search](diagrams/sequence-open-search.png)

### Behaviour — type and search

One embedding per request, three similarity reads, and only the answer to the text still in the
field is shown.

![Sequence diagram for typing and searching](diagrams/sequence-type-search.png)

### Behaviour — a search that fails

When Azure OpenAI fails, the API answers 503 and the panel keeps the text with "Try again".

![Sequence diagram for a failed search](diagrams/sequence-search-failed.png)
