# File stories by topic

## Overview

Christian Fitness publishes the community's news as _stories_. This feature is how a story is
filed: under which topics it sits, which label it carries, and which topic lists hold it
(`L1-024`). It replaces the six story sections. It is **designed, not yet built**: the code still
keeps one `Story.Section`. [ADR 0126](../../../adr/0126-topics-replace-sections-and-site-search.md)
records the decisions.

The feature has no page of its own. The editor (`publishing/write-review-publish-story`) files a
story; the topic pages (`view-topic-page`), the topic navigation (`navigate-topics`), search
(`search-site`), the feeds (`publish-rss-feeds`) and every place a story is labelled read the
result.

- **topic** — one of 24 fixed subjects a story is filed under, each with a slug, a name and a
  description
- **main topic** — one of the seven topics at the top level; Pros has no sub-topic
- **sub-topic** — one of the 17 topics under a main topic
- **popular topics** — the eight sub-topics the topic navigation offers first
- **filed main topic** — the one topic, main or sub-topic, that an Admin chooses as the story's
  main one; it gives the story its label
- **further topics** — up to two other topics the same story is also filed under
- **catalogue** — the fixed list of the 24 topics in their order

The words "main topic" have two meanings in the requirements. A *level* of the catalogue has seven
main topics. A *story* has one filed main topic, which may be a sub-topic. This document says
"filed main topic" for the second.

## Description

### Catalogue

The catalogue is code, not data. There is no topic table and no endpoint that lists topics.

- **`Topic`** (new, `ChristianFitness.Domain/News`) — record of `Slug`, `Name`, `Description` and
  `ParentSlug`, which a main topic leaves empty.
- **`Topics`** (new, Domain) — the 24 topics in `L2-087`'s order. It answers `Every`, `Mains`,
  `Popular` (Running, Strength, Workouts, Meal Prep, Fasting, Mental Health, Church Sports,
  Events), `BySlug(slug)`, `SubTopicsOf(slug)`, `MainOf(slug)` and `Covering(slug)`: the slug
  itself and, for a main topic, its sub-topics' slugs.
- **`domain/src/news/topics.ts`** (new) — the same list and helpers for both web apps, with
  `topicName(slug)` for labels and `matchTopics(text)` for search. The domain library's tests and
  the backend's tests read one inline case table of slug, name, description, main topic and order,
  so the two copies cannot differ unnoticed.

Slugs are the values on the wire, in addresses and in the database. `faith-body` replaces the
three spellings of one section in the current code (`FaithAndBody`, `faith-and-body`,
`faith-body`).

### Filing a story

- **`Story`** — loses `Section` and gains `MainTopic` (nullable slug) and `MoreTopics` (zero to two
  slugs). `StoryContent` carries both, so `Story.Edit` and `Story.UpdatePublished` apply them with
  everything else the editor writes. `StorySection` is removed.
- **`StoryConfiguration`** (in `Persistence/Configurations/BylineConfiguration.cs`) — maps
  `MainTopic` as text of at most 32 characters and `MoreTopics` as a primitive collection
  (`text[]`), as `FormerSlugs` is stored.
- **`StoryFieldsValidator`** — refuses a save whose topics are not valid, with 400
  `validation_failed` and one of these field codes. Nothing of the request is saved.

| Field code      | The request                                      |
| --------------- | ------------------------------------------------ |
| `topic_invalid` | names a topic that is not in the catalogue       |
| `topic_limit`   | names more than two further topics               |
| `topic_repeated`| names one topic twice, the filed main one included |

- **Publishing and scheduling** — `StoryGoesOutValidator` refuses a story with no filed main topic
  with the field code `topic_required`, in place of `section_required`. A draft may have none.

### Topic lists and labels

- **`PublishedStories.InTopic`** (new method beside `PublishedStories.At`) — narrows the readable
  stories to those whose filed main topic or a further topic is in `Topics.Covering(slug)`. It
  filters story rows, so a story filed under two sub-topics of one main topic appears once in that
  main topic. A sub-topic holds only the stories filed under it.
- **Label** — every surface shows the catalogue name of the story's filed main topic: the front
  page, topic pages, the story, search, the newsletter and its web version, and the console. API
  answers carry the slug as `topic`; the client names it. A story with no topic shows no label.
- **Feeds** — a feed item's category is the same name (`publish-rss-feeds`).

### Filing the stories that had sections

The release's EF Core migration, **`ReplaceSectionsWithTopics`** (new), adds `MainTopic` and
`MoreTopics`, fills `MainTopic` from `Section` with one SQL statement, then drops `Section`.

| Stored `Section` | Filed main topic         |
| ---------------- | ------------------------ |
| `Training`       | `training`               |
| `Nutrition`      | `nutrition`              |
| `FaithAndBody`   | `faith-body`             |
| `Community`      | `community`              |
| `Pros`           | `pros`                   |
| `Events`         | `events` (a sub-topic of Community) |
| none             | none                     |

The statement writes no other column. Status, publication time, `Version`, `EditedAt` and
`ActivityAt` stay as they were (`L2-087` AC6). **`LegacySections`** (new, Domain) holds the same
table for sent newsletter issues, which keep their stored section names
(`read-newsletter-on-web`). The migration's SQL is literal, so a later change to the catalogue
cannot change what the migration did.

Dropping the column means the earlier API release cannot read stories afterwards. Going back needs
a database restore or a reverse migration.

### Open questions

- **Proving the migration.** Backend tests use EF Core InMemory (`AGENTS.md`), which runs no SQL.
  How the statement is proved before release, such as a run on a restored copy of the database, is
  `<TO SUPPLY>`.

## Requirements

The feature realizes the following level-2 (L2) requirement. The specification states its
requirements as acceptance criteria; the text below condenses those criteria faithfully.

| L2 ID    | Refines (L1) | Requirement |
| -------- | ------------ | ----------- |
| `L2-087` | `L1-024`     | The topics shall have the names, slugs, descriptions, levels and order the specification lists: seven main topics and 17 sub-topics, with no sub-topic under Pros. The popular topics shall be Running, Strength, Workouts, Meal Prep, Fasting, Mental Health, Church Sports and Events, in that order. A story shall have one main topic, required to publish or schedule it, and up to two more, all different, each any main topic or sub-topic; a request with more, with a topic twice or with an unlisted topic shall be refused with nothing saved. A sub-topic shall hold the published stories filed under it, and a main topic those filed under it or under any of its sub-topics, each once. A story's label, everywhere, shall be the name of the topic chosen as its main one. The release's data migration shall keep each story's status and publication time and make its main topic Training, Nutrition, Faith & Body, Community or Pros for the section of the same name, and the Events sub-topic for Events; a story with no section shall have no topic. |

## Diagrams

### System context

Admins file stories; readers meet them by topic.

![C4 system context for filing stories by topic](diagrams/c4-context.png)

### Containers

Both web apps carry the catalogue; the API holds the rules, and the database holds each story's
slugs. The CLI applies the migration.

![C4 container view for filing stories by topic](diagrams/c4-container.png)

### Components

The validators and the topic query read the one Domain catalogue.

![C4 component view for filing stories by topic](diagrams/c4-component.png)

### Class structure

A `Story` holds slugs; `Topics` gives them their names and their places.

![Class diagram for filing stories by topic](diagrams/class.png)

### Behaviour — file a story

A save with a topic outside the catalogue, a repeat or too many topics changes nothing.

![Sequence diagram for filing a story](diagrams/sequence-file-story.png)

### Behaviour — file the stories that had sections

The release migrates before the new API starts (`operations/deploy-and-migrate`).

![Sequence diagram for filing the stories that had sections](diagrams/sequence-migrate-sections.png)
