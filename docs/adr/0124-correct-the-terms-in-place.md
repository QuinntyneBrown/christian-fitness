# 0124. Correct the Terms in place

## Status

Accepted, 29 November 2026. A one-time departure from `L2-067` AC6 (journey 37). **The owner should
confirm it.**

## Context

The Terms said of professionals, "We check them", and that the team reviews applications before
publishing a listing. With professionals listed from public pages (ADR 0121) both are false.
`L2-067` AC8 requires statements to be true. AC6 requires a change that matters to be emailed to
members at least 30 days before it takes effect. The owner set a hard limit for this release: no
email is sent. Waiting 30 days would publish the listings under a false statement.

## Decision

- The two sentences are corrected now. The text says it was corrected on 29 November 2026 and why.
- The version in force stays 1 April 2026: no new version, schedule, banner or announcement, and
  `cf announce-legal-change` is not run.
- The dated copy at `/terms/2026-04-01` stays as members accepted it.
- The Privacy Policy is **not** changed: it promises 30 days' notice of meaningful changes.

## Consequences

The live Terms differ from the dated copy of the same version. If the owner judges this a change
that matters, they should publish a new version with notice. The owner should also decide on a
Privacy Policy version that describes the business details kept about listed non-members.
