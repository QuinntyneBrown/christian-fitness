# 0123. CF Team is the only starting byline

## Status

Accepted, 29 November 2026. Builds `L2-085` (journey 37). Amends `L2-077` AC2 and
[ADR 0094](0094-manage-bylines.md).

## Context

The seed gave a new deployment the mocks' five bylines. Four are made-up people. All site content
is now real and from CF Team.

## Decision

- The seed adds CF Team only. Every shipped story runs under it.
- `cf seed` removes the four made-up bylines once (`cleanup:mock-bylines`), each audited. One a
  story runs under, or whose name or bio someone rewrote, stays.
- No shipped story or listing has an image: none had a licence that clearly allowed it.

## Consequences

The mocks still show the made-up names as sample data. They are not published anywhere.
