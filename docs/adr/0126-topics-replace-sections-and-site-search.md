# 0126. Topics replace sections, and site search

## Status

Accepted, 29 November 2026. A design decision for behaviour not yet built. Its search read and its word matching without an index are superseded by ADR 0127. Supersedes in part ADR
0071 (the section address), ADR 0072 (which reads `public-reads` counts, and the feeds that exist),
ADR 0107 (the sections of the front page) and ADR 0110 (how many feeds Subscribe lists).

## Context

`L2-087` to `L2-090` replace the six story sections with seven main topics and 17 sub-topics, add
topic navigation and topic pages, and add a search over stories and topics. `L2-001`, `L2-008`,
`L2-034`, `L2-060`, `L2-061`, `L2-068`, `L2-069` and `L2-084` change with them. The code built on
sections differs in four places:

- `Story.Section` is one nullable value of the `StorySection` enum, stored as its C# name
  (`FaithAndBody`), named `faith-and-body` on the wire and `faith-body` in feed and page addresses.
- Each sent `NewsletterIssue` keeps, as JSON, the section name each story had when it was sent.
- `ContentImporter` records each shipped piece it adds and never reads a recorded one again, so a
  change to `stories.json` does not reach a store that already has the story.
- The `public-reads` limiter does not count a signed-in caller, while `L2-090` AC12 counts searches
  with or without an account.

## Decision

- **The topic list is code.** A Domain catalogue holds each topic's slug, name, description, main
  topic and order, as `L2-087` lists them. The domain library mirrors it in `news/topics.ts`. Both
  stacks' tests read one inline case table (`AGENTS.md`, "Contracts"). There is no topic table, no
  endpoint that lists topics and no way to edit them.
- **A story keeps slugs.** `Story` keeps a nullable main-topic slug and up to two further slugs as a
  primitive collection (`text[]`), as it keeps `FormerSlugs`. The API sends and accepts the same
  slugs that addresses use, so `faith-body` is the one spelling. Labels come from the catalogue.
- **A data migration files the old stories.** The release's EF Core migration adds the two columns,
  fills the main topic from the section (`L2-087` AC6: the same-named main topic, and the `events`
  sub-topic for Events) and drops `Section`. It changes no status, publication time, `Version`,
  `EditedAt` or `ActivityAt`, so no list reorders and no open editor is refused as stale.
- **Sent issues are not rewritten.** The stored JSON of a sent issue stays as it was sent. Reading
  it maps each old section name to its topic by the same table (`faith-and-body` to `faith-body`,
  `events` to the `events` sub-topic). Without the mapping those labels would disappear.
- **Two reads of their own.** `GET /api/public/topics/{slug}/stories?skip=` serves a topic page and
  `GET /api/public/story-search?q=` serves search. Both sit outside `api/public/stories/{slug}`, so
  no story slug can hide them (the reason ADR 0107 gave for Most read).
- **Search matches in the database, without an index.** A story matches when its headline, summary
  or byline name contains the trimmed text without regard to case, over `PublishedStories.At`,
  newest first, at most six. Blank text answers the four newest stories. The client matches topic
  names against its own catalogue. Text over 100 characters is refused 400 `validation_failed` with
  its own field code; the `query_too_long` code of the directory is not used, because it would
  replace `validation_failed` as the problem's code. A search index waits for a measured need
  (`L2-036`).
- **Search counts signed-in callers.** The search endpoint uses the same `public-reads` window and
  the same client-address partition, and is marked to be counted with a session too (`L2-034` AC4,
  `L2-090` AC12). Every other public read still leaves a signed-in caller uncounted, so a church
  network full of members cannot spend the window by reading.
- **Page heads name eight feeds.** The landing page and Subscribe name All stories and the seven
  main topics (`L2-060` AC3). Sub-topic feeds exist and are reached from their topic pages.
- **The pages compose the topic chrome.** The routed story, topic and front pages compose the topic
  masthead or the member topic row, the left menu, the flyout and the search panel. `MemberShell`
  and the initial bundle gain none of it. The flyout is opened with CDK Dialog, which owns its
  modal behaviour and focus (ADR 0017). The menu's open branches and the search's state each live
  in a service behind a contract and token. The left menu shows from `--layout-breakpoint-xl`
  (80 rem, 1280 px), not from the XL viewport of the requirements' definitions.
- **Old section addresses show the front page.** `/?section=` is ignored and not redirected
  (`L2-001` AC3). The five earlier feed addresses keep working (`L2-060` AC1).

## Consequences

- Adding or renaming a topic is a release, in both stacks, with a migration when a slug changes.
- Dropping `Section` leaves the earlier API release unable to read stories. Going back needs a
  database restore or a reverse migration; the release notes say which.
- The old section names survive only in the mapping that reads sent issues.
- The 53 shipped stories in `stories.json` need a main topic chosen by their content; mapping them
  by section alone would leave most sub-topic pages without stories of their own. That reaches only
  a store that has not imported them. In one that has, they get the migration's mapping, and an
  Admin can file them again (`L2-087` AC6).
- A `contains` search reads every published story. It is adequate at the shipped catalogue's size
  and is checked against `L2-036` before the catalogue grows large.
- Members on a story or topic page see the member footer below the whole page, under the topic
  column, because the footer belongs to the shell. The mock draws it beside the column.
