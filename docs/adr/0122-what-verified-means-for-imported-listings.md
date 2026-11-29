# 0122. What Verified means for imported listings

## Status

Accepted, 29 November 2026. Builds `L2-081` AC3 (journey 37). Amends `L2-054`'s "Staff check every
listing before it is published" for imported listings.

## Context

The owner decided that a listing whose existence is confirmed on the internet is verified enough,
and is not labelled unverified.

## Decision

An imported listing is published with `IsVerified` true. For it, Verified means only: CF Team
confirmed from public sources that it exists and is active. It does not mean its credentials were
checked, nor that it is a partner of Christian Fitness or endorses it. The evidence for each is in
the [research log](../content/research-log.md). The listing keeps its `SourceUrl` and shows it.

## Consequences

The same mark covers listings staff checked with the four suggestion checks (ADR 0090), which is a
stronger check. The Source link on an imported profile tells the two apart.
