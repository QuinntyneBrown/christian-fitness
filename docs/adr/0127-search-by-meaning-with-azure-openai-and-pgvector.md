# 0127. Search by meaning with Azure OpenAI and pgvector

## Status

Proposed, 29 November 2026. A design decision for behaviour not yet built. Supersedes in part ADR
0126: its decisions "Search matches in the database, without an index" and the
`GET /api/public/story-search?q=` read, and its consequence that a `contains` search reads every
published story. Its other decisions stand, among them that search counts signed-in callers.

## Context

`L2-091` replaces word matching with search by meaning, and `L2-090` widens site search from
stories to stories, events and directory listings. The owner chose, when the requirements were
written:

- Azure OpenAI makes the embeddings, so text stays within the Azure tenant that already hosts the
  app and its PostgreSQL Flexible Server.
- Vectors only: no word matching, not even as a fallback when Azure OpenAI fails (`L2-091` AC4).
- A similarity floor held as a setting, chosen against the shipped content (`L2-091` AC3).
- A save never fails because of search, and a release backfills what is already published
  (`L2-091` AC5, AC6).

The app has one database, PostgreSQL 16 on Azure's flexible server, which offers the `vector`
(pgvector) extension once it is in the server's `azure.extensions` allow-list. The API already runs
a leased background clock for due jobs (ADR 0069, ADR 0104), and the release job runs CLI commands
before the new code is served (`L2-041`).

## Decision

- **Embeddings come from Azure OpenAI**, through an `IEmbeddings` port in Application and
  `AzureOpenAiEmbeddings` in Infrastructure, on a named `HttpClient`. The endpoint, deployment,
  key and dimensions are settings; the key is a Container Apps secret. The model and its
  dimensions are not yet chosen.
- **Vectors live in PostgreSQL with pgvector**, in one `search_embeddings` table keyed by kind and
  item, with an HNSW index on cosine distance. The item tables do not change. The release adds
  `VECTOR` to `azure.extensions` beside `PG_TRGM`, and `cf migrate` creates the extension.
  A separate search service (Azure AI Search or a vector database) is not used.
- **Indexing never blocks a save.** Publish and update handlers do not call Azure OpenAI. Each
  embedding keeps a hash of the text it was made from. `EmbedPendingContentCommand` embeds every
  visible item whose embedding is missing or whose text hash differs. `PublishingClock` runs it
  every tick under its lease; `cf embed` runs it at release, after `cf seed`, until nothing is
  pending.
- **One read serves search.** `GET /api/public/search?q=` replaces the planned `story-search`. It
  embeds the trimmed text once, then reads the closest six stories, four events and four listings
  that anyone can see, at or above `Search:MinimumSimilarity`. Blank text answers the four newest
  stories with no embedding made. When Azure OpenAI fails, it answers 503 ProblemDetails with code
  `search_unavailable`, and the panel shows a failed search.
- **Only published text leaves the system.** The embedded text is a story's title, summary and
  text, an event's title and description, and a listing's name and public description, never a
  member's details. Telemetry records the call to Azure OpenAI by its route template, never its
  body, and no log holds the search text.
- **Tests do not call Azure OpenAI or pgvector.** Backend tests bind a fake `IEmbeddings` with a
  fixed vector per text, which can be made to fail, and a fake `ISimilarSearch` that ranks by a
  supplied table, since EF Core InMemory has no vector operators. The SQL of
  `PgvectorSimilarSearch` is therefore not covered by the acceptance tests; how it is proven is
  not yet decided.

- **Region and tier.** The resource `oai-christian-fitness` is in Canada Central, with the model
  deployed as `GlobalStandard`, the only tier Azure offers for `text-embedding-3-small` there. The
  resource and its data at rest stay in Canada. Azure may process each request in any of its regions,
  whether the request carries published text or the words a member searched for. The owner accepted
  this on 2026-11-29.

## Alternatives considered

- **Azure AI Search.** It offers vector and hybrid search as a service, but adds a second store to
  provision, keep in step and pay for, while the content already lives in PostgreSQL. Rejected.
- **A local embedding model in the API.** It keeps text in the container, but grows the image and
  the API's CPU and memory. The owner chose Azure OpenAI.
- **Hybrid ranking, or word matching as a fallback.** It keeps exact names findable, but the owner
  chose vectors only (`L2-091` AC2, AC4).
- **Embedding inside the save.** It makes an item searchable at once, but a slow or failing Azure
  OpenAI would slow or fail publishing, which `L2-091` AC5 forbids.

## Consequences

- Each search costs one call to Azure OpenAI. The panel's 300 ms delay and the `public-reads`
  limit bound how many a client can make.
- A newly published or edited item is missing from results until the next tick, about 30 seconds.
- When Azure OpenAI is down, search fails for everyone; there is no fallback.
- Exact names and words are found only as far as their embeddings are close; a person's name in a
  listing may rank below an item that is close in meaning.
- Changing the embedding model or its dimensions needs a migration of the column and every
  embedding made again.
- The release needs Azure OpenAI provisioned in `tools/deploy/provision.sh` and its settings
  documented before the first deploy that serves search.
- The model, its dimensions, the similarity floor, the index parameters, the batch size, the
  timeout, and whether a failed `cf embed` fails the release are still to be decided.
