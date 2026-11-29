# Publish RSS feeds

## Overview

Readers who prefer a feed reader to email follow the community's stories by RSS, with no email
and no account (`L1-018`). Christian Fitness publishes one feed of all stories and one per topic.
The Subscribe screen lists the main ones with each address to copy or open in Feedly (mock
`docs/mocks/pages/subscribe/`, the `rss` section of `default` and the state `copied`).

The built feeds are All stories and five section feeds. Topic feeds, the eight feeds Subscribe and
the page heads name, and the topic categories are **designed, not yet built**
([ADR 0126](../../../adr/0126-topics-replace-sections-and-site-search.md)).

- **feed** — RSS 2.0 document of the 30 newest published stories, of all topics or of one
- **All stories feed** — the feed at `/feed`
- **topic feed** — the feed of one of the 24 topics at `/<topic-slug>/feed`
- **main topic** — one of the seven topics at the top level; its feed includes its sub-topics' stories (`file-stories-by-topic`)
- **conditional request** — a request that repeats the `ETag` or `Last-Modified` a feed gave, answered 304 with no body while nothing changed
- **stories a week** — about how many stories a feed carries in a week, shown beside each feed

Feeds are public reads: they need no account, set no cookie, and are rate limited per client IP
(`L2-034` AC4–5, `L2-060` AC7, ADR 0072). A feed carries nothing that identifies or reaches a member, and never a draft or a
removed story (`L2-060` AC6). The landing page and Subscribe name eight feeds in the document
head, so a reader finds them from the site's address (`L2-060` AC3). A sub-topic's feed is reached
from its topic page (`view-topic-page`).

## Description

### Christian Fitness API

- **`StoryFeeds`** — static catalogue in `ChristianFitness.Domain/News`, now built from `Topics`:
  the All stories feed, and for each of the 24 topics a `FeedDefinition` (`Name`, `Path`,
  `Topic`) at `/<slug>/feed`. `BySlug` answers any topic's feed, else none. `Listed` is All
  stories, then the seven main topics in the catalogue's order. The earlier addresses
  `/events/feed`, `/training/feed`, `/nutrition/feed`, `/faith-body/feed` and `/community/feed`
  are those topics' feeds, so they keep working (`L2-060` AC1). `/pros/feed`, a 404 today, becomes
  a feed.
- **`FeedsController`** — `[AllowAnonymous]` controller mapped at the site's root, not under
  `api/`: `GET feed` and `GET {topic}/feed`. Each sends one **`GetStoryFeedQuery`** with the
  topic slug and the request's `If-None-Match` and `If-Modified-Since` values, and returns an
  **`RssFeedResult`**. `UseAntiforgeryTokens` sets its token cookie only on `/api` answers, so a
  feed, outside `/api`, sets no cookie (`L2-060` AC7).
- **`public-reads` policy** — the named ASP.NET Core policy limits covered requests per client IP
  to 120 per minute in a six-segment sliding window. A refusal is 429 ProblemDetails with code
  `too_many_requests` and `Retry-After` (`L2-034` AC4–5). Requests reaching the API count even
  when the feed output cache serves them.
- **Feed output cache** — keeps each rendered feed for 15 minutes. Publishing, unpublishing or
  editing a published story evicts `/feed` and, for every topic the story was filed under before
  and after the change, that topic's feed and its main topic's, by tag (the lower-cased path), through **`IStoryFeedCache`**. The publishing clock
  evicts the same when it stores a due Scheduled story as Published, so a kept feed shows it within
  a tick ([ADR 0108](../../../adr/0108-follow-stories-by-rss.md)). Only a 200 without a cookie is
  kept, keyed by its path alone. Cached responses retain the conditional request behaviour; `ETag`
  and `Last-Modified` are refreshed on the next render. A reader or intermediary may retain a fresh
  response for up to 900 seconds after API eviction (ADR 0072).
- **`GetStoryFeedHandler`** — an unknown topic is 404 `not_found`. It reads the 30
  newest effectively Published stories (of `PublishedStories.InTopic`, or all), including Scheduled stories
  whose `PublishAt` has passed ([ADR 0069](../../../adr/0069-scheduled-work.md)), newest effective
  publication time first
  (`L2-060` AC1, AC6). Its `ETag` is a strong hash of the items' ids, `EditedAt`, publication times
  and author names, so an edit, a new story, an unpublished one or a renamed byline changes it;
  `Last-Modified` is the newest change (`ActivityAt`, or the scheduled time of a story that became
  visible on read) of any story that has ever gone out, under any topic, so a story leaving a feed
  still moves its date on (ADR 0108). When the request's validators match
  (**`FeedValidators.NotModified`**: `If-None-Match` decides alone when sent, else
  `If-Modified-Since` to the second) it answers `NotModified` and the result writes 304 with no
  body (`L2-060` AC2).
- **`RssFeedResult`** — `IActionResult` in the Api layer that writes RSS 2.0 with
  `System.Xml.XmlWriter` (which escapes every value) as `application/rss+xml; charset=utf-8`, with
  `Cache-Control: public, max-age=900`, `ETag` and `Last-Modified` (`L2-060` AC2). The channel
  names the feed, its address and the site. Each item has `title`, `link`
  (`<MemberApp:BaseUrl>/stories/<slug>`), `description` (the summary, as text), `category` (the
  name of the story's filed main topic), `dc:creator` (the byline; RSS `author` would need an email address), `pubDate`
  (RFC 1123) and `guid isPermaLink="false"` set to `urn:uuid:<story id>`, which stays the same when
  the slug changes (`L2-060` AC1). Addresses come from `MemberAppAddress`, never from the request's
  `Host`.
- **`PublicStoriesController`** — `[AllowAnonymous]`, rate limited by `public-reads`;
  `GET /api/public/feeds` sends **`ListFeedsQuery`**, whose handler answers eight `FeedSummaryDto`
  (`name`, absolute `url`, `storiesPerWeek`, `isAll`), All stories first. `storiesPerWeek` is the
  number of stories readers see in the feed published over the last 28 days, divided by 4 and
  rounded half up (ADR 0110). All stories counts every story. A main topic counts its own and its
  sub-topics' stories, each story once. A story filed under two main topics counts in both, so the
  seven numbers can add up to more than All stories.
- **Telemetry** — routes are recorded as their templates (`feed`, `{topic}/feed`); no
  validator, query string or address is recorded.

### Member web app

- **Document head** — `projects/web/src/index.html` carries one
  `<link rel="alternate" type="application/rss+xml" title="Christian Fitness: All stories"
href="/feed">` and one per main topic's feed, in Subscribe's order: eight links. Every page of the member app, the landing page and
  Subscribe included, is served from that file, so the head names the feeds whichever address a
  reader starts from (`L2-060` AC3).
- **Footer** — the landing page closes with the footer's news variant (`cf-footer variant="news"`,
  block `site-footer`): the copyright line, then RSS with its mark, Privacy and Terms. With
  Subscribe (journey 27) the variant reads Newsletter (`/subscribe`), RSS (`/subscribe#rss`),
  Privacy and Terms (ADR 0108, ADR 0110).
- **Feeds section of `SubscribePage`** (journey 27) — the page (`subscribe-to-newsletter`) also binds
  `FEEDS_SERVICE` to `HttpFeedsService` and `CLIPBOARD_SERVICE` to `NavigatorClipboard` on its
  `providers` and asks `list()`. The section (block `rss`, heading "Prefer RSS?", with the
  `id="rss"` the landing page's link targets) renders **`cf-feed-list`**
  (components library, blocks `rss`, `feed-list` and `feed`, `feed--all` for All stories, which
  comes first and stands out) with name, "~N a week", the address as text (`feed__url`), Copy URL and
  Open in Feedly (`L2-060` AC4). At XS each feed's actions sit under its address (`L2-057` AC9).
- **Copy URL** — writes the feed's address through `CLIPBOARD_SERVICE`. On success one
  **`CopiedFlag`** (`news/read-story`) with the address last copied makes that feed's button read
  "Copied" for 2,000 ms, and a `p role="status"` says "Feed address copied"; copying another feed
  moves "Copied" to it. When the clipboard refuses, the list selects the address text so it can be
  copied by hand (`L2-060` AC5). The page disposes the flag on destroy. If the feeds get no
  answer, the section shows its heading and text without a list (ADR 0110).
- **Open in Feedly** — a link built by **`feedlyUrl(feedUrl)`** (pure helper in the `domain`
  library: `https://feedly.com/i/subscription/feed/` followed by the encoded address), with
  `target="_blank"` and `rel="noopener noreferrer"`, and visually hidden text naming the feed and
  "(opens in a new tab)" (`L2-060` AC4).
- **`FeedsApi` / `FEEDS_SERVICE`** — contract and token in the `api` library; `HttpFeedsService`
  implements `list()`.

### Open questions

- **Feed addresses.** The production origin is `https://www.christian.fitness`, so the all-stories
  feed is `https://www.christian.fitness/feed`. Addresses follow `MemberApp:BaseUrl`.

The future nginx configuration copied by `frontend/Dockerfile` proxies exact `/feed` and
`~ ^/[a-z0-9-]+/feed$` to the API before the `static.conf` include, its regex locations and the
SPA fallback (ADR 0072). Every topic slug matches that rule, so `frontend/deploy/nginx.conf` needs
no new location for topic feeds. Unknown slugs receive the API's 404.

## Requirements

The feature realizes the following level-2 (L2) requirement. Each L2 requirement refines a level-1
(L1) requirement, cited by identifier. The specification states its requirements as acceptance
criteria; the text below condenses those criteria faithfully.

| L2 ID    | Refines (L1) | Requirement                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                      |
| -------- | ------------ | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `L2-060` | `L1-018` | `/feed` shall answer a valid RSS 2.0 document (`application/rss+xml`) of the 30 newest published stories with title, link, summary, main topic, author, publication date and a permanent id; `/<topic-slug>/feed`, for each main topic and sub-topic, shall answer the same for that topic, a main topic's including its sub-topics'. `/events/feed`, `/training/feed`, `/nutrition/feed`, `/faith-body/feed` and `/community/feed` shall keep working. A repeated request with the feed's `ETag` or `Last-Modified` shall be answered 304 with no body while nothing changed. Each rendered feed shall be output-cached for 15 minutes with `Cache-Control: public, max-age=900`, and affected entries shall be evicted by tag on publication, unpublication or edits to published stories. The document head of the landing page and Subscribe shall name All stories' feed and the seven main topics', in Subscribe's order (`<link rel="alternate" type="application/rss+xml">`). Subscribe's feeds shall show "All stories" first and standing out, then the seven main topics' feeds, each with name, about how many stories a week, its address as text, "Copy URL" and "Open in Feedly", which opens the reader in a new tab with the feed's address; a sub-topic's feed is reached from its topic page. "Copy URL" shall put the address on the clipboard, read "Copied" for about 2 seconds with a `status` message, and select the address when the clipboard refuses. A draft or removed story shall not be in a feed, and a feed shall carry nothing that identifies or reaches a member. A feed shall need no account, set no cookie and be rate limited per client IP by `public-reads` (L2-034). |

## Diagrams

### System context

Readers find and copy feed addresses in Christian Fitness; their feed readers poll the feeds.

![C4 system context for publishing RSS feeds](diagrams/c4-context.png)

### Containers

nginx serves the member app and proxies `/api/` and the feed paths to the API, which reads
published stories from the database.

![C4 container view for publishing RSS feeds](diagrams/c4-container.png)

### Components

`FeedsController` sends `GetStoryFeedQuery` and writes an `RssFeedResult`; the Subscribe page lists
feeds through `FEEDS_SERVICE` and copies addresses through `CLIPBOARD_SERVICE`.

![C4 component view for publishing RSS feeds](diagrams/c4-component.png)

### Class structure

`StoryFeeds` defines All stories and the 24 topic feeds; `GetStoryFeedHandler` answers a `StoryFeed` of at most 30
`FeedItem`, which `RssFeedResult` writes.

![Class diagram for publishing RSS feeds](diagrams/class.png)

### Behaviour — read a feed

A feed request is limited per client IP, answered 304 when its validators still match, and otherwise
written as RSS 2.0 with caching headers and no cookie (`L2-060` AC1, AC2, AC6, AC7).

![Sequence diagram for reading a feed](diagrams/sequence-read-feed.png)

### Behaviour — list feeds and copy an address

Subscribe lists All stories first, then the seven main topics; Copy URL reads "Copied" for about 2 seconds or
selects the address when the clipboard refuses (`L2-060` AC4, AC5).

![Sequence diagram for listing feeds and copying an address](diagrams/sequence-copy-feed-url.png)
