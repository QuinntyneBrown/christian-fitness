# Index content by meaning

## Overview

Site search finds stories, events and directory listings by meaning (`L1-024`,
[search the site](../search-site/README.md)). For that, each published item needs an
_embedding_ of its text, made by Azure OpenAI and kept in the database. This feature makes and
keeps those embeddings: when an item is published or its searchable text changes, and once at
release for what was published before. It is **designed, not yet built**. [ADR 0127](../../../adr/0127-search-by-meaning-with-azure-openai-and-pgvector.md)
records the choice of Azure OpenAI and pgvector.

- **embedding** — list of numbers a language model gives a text, placed so that texts close in
  meaning are close together
- **searchable text** — the text of an item that is embedded: a story's title, summary and text;
  an event's title and description; a listing's name and description (`L2-091` AC1)
- **text hash** — a hash of the searchable text, kept with the embedding, so a changed text is
  seen and an unchanged one is not embedded again
- **pending item** — a published item with no embedding, or with one whose text hash differs from
  its current text
- **pgvector** — the PostgreSQL extension that stores vectors and finds the closest ones

## Description

### Storage

- **`SearchEmbedding`** (new domain entity, table `search_embeddings`) — `Kind` (`Story`, `Event`,
  `Listing`), `ItemId`, `Embedding` (`vector`), `TextHash` and `MadeAt`, keyed by kind and item.
  One table serves all three kinds, so `ISimilarSearch` reads one index. The item's own table is
  unchanged.
- **Index** — an HNSW index on `Embedding` with cosine distance. Its build parameters are
  `<TO SUPPLY>`.
- **Extension** — the migration creates `vector`. The release's "Allow the database's extensions"
  step adds `VECTOR` to the server's `azure.extensions` allow-list, as it does `PG_TRGM`.
- **Dimensions** — those of the deployed embedding model; the model and its dimensions are
  `<TO SUPPLY>`. Changing the model needs every embedding made again.

### Making embeddings

- **`SearchableText`** (new domain service) — builds the searchable text and its hash for a story,
  an event or a listing. It reads only published content and never a member's name, contact or
  anything else that identifies one (`L2-091` AC7). A listing's description is the public one.
- **`EmbedPendingContentCommand` / `EmbedPendingContentHandler`** (new) — finds pending items that
  anyone can see (a published story, a published event that has not started and is not cancelled,
  a published listing), builds their text, asks `IEmbeddings` for a batch, and upserts one
  `SearchEmbedding` per item. It answers how many it made. An embedding whose item is no longer
  visible stays, and search does not read it. The batch size is `<TO SUPPLY>`.
- **No wait on save** — the publish and update handlers of stories, events and listings do not
  call Azure OpenAI; a save succeeds whatever Azure OpenAI does (`L2-091` AC5). The item is pending
  until the next run makes its embedding, and is not a result until then.
- **`PublishingClock`** — gains `EmbedPendingContentCommand` as a due job, run under its lease
  like the others, every tick. A failed run is logged by the exception's type only, and the next
  tick tries again, so a failure while embedding leaves the items pending (`L2-091` AC5).
- **`IEmbeddings` / `AzureOpenAiEmbeddings`** (shared with search) — calls the Azure OpenAI
  embeddings endpoint of the configured deployment through a named `HttpClient`. A failure,
  refusal or timeout raises `EmbeddingsUnavailableException`. Its timeout is `<TO SUPPLY>`.
  Telemetry records the call by its route template, never its body.

### Backfill at release

- **`cf embed`** (new CLI command) — sends `EmbedPendingContentCommand` until nothing is pending,
  and prints how many it made. A second run finds nothing pending and makes none (`L2-091` AC6).
- **Release** — the release job runs `cf migrate`, `cf seed`, then `cf embed`. Whether a failure
  of `cf embed` fails the release is `<TO SUPPLY>`; the clock catches up either way.

### Settings

| Setting | Purpose |
| ------- | ------- |
| `Search:Embeddings:Endpoint` | The Azure OpenAI resource's endpoint. |
| `Search:Embeddings:Deployment` | The embedding model's deployment name. |
| `Search:Embeddings:ApiKey` | Its key, held as a Container Apps secret. |
| `Search:Embeddings:Dimensions` | The model's dimensions, matching the column. |

They are documented in `tools/deploy/` and `operations/deploy-and-migrate` in the same change.
`tools/deploy/provision.sh` gains the Azure OpenAI resource and its deployment. Backend tests
bind a fake `IEmbeddings` that answers a fixed vector per text and can be made to fail.

## Requirements

The feature realizes the following level-2 (L2) requirements. The specification states its
requirements as acceptance criteria; the text below condenses those criteria faithfully.

| L2 ID    | Refines (L1) | Requirement |
| -------- | ------------ | ----------- |
| `L2-091` | `L1-024`     | When a story, an event or a listing is published, or its searchable text changes while published, an embedding of that text shall be made with Azure OpenAI and kept with it: a story's title, summary and text; an event's title and description; a listing's name and description (AC1). If Azure OpenAI fails while an item's embedding is made, the save shall still succeed and the embedding shall be made again later; until then the item shall not be a result (AC5). When the release's CLI step runs, each item published before it without an embedding shall get one, and running it again shall make none it already made (AC6). Only search text and published content shall be sent to Azure OpenAI, nothing identifying a member, and no log, metric or span shall hold the search text (AC7). |

## Diagrams

### System context

Staff and listing owners publish; the system sends published text to Azure OpenAI.

![C4 system context for indexing content by meaning](diagrams/c4-context.png)

### Containers

The API saves content without waiting; its clock and the release's CLI make the embeddings.

![C4 container view for indexing content by meaning](diagrams/c4-container.png)

### Components

One handler serves the clock and the CLI, through the `IEmbeddings` port.

![C4 component view for indexing content by meaning](diagrams/c4-component.png)

### Class structure

One `SearchEmbedding` row per visible item, with the hash of the text it was made from.

![Class diagram for indexing content by meaning](diagrams/class.png)

### Behaviour — publish, then embed

The save returns at once; the next tick makes the embedding.

![Sequence diagram for publishing and embedding](diagrams/sequence-publish-and-embed.png)

### Behaviour — embedding fails

Nothing is written, the items stay pending, and a later tick tries again.

![Sequence diagram for a failed embedding](diagrams/sequence-embedding-fails.png)

### Behaviour — backfill at release

`cf embed` makes what is missing; a second run makes nothing.

![Sequence diagram for the release backfill](diagrams/sequence-backfill.png)
