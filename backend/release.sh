#!/bin/sh
# The release job's command (ADR 0047): migrate, seed, then embed for search (ADR 0127), before the API
# of this image is served. cf embed never fails the release: the publishing clock catches up.
set -e
dotnet /app/cli/cf.dll migrate
dotnet /app/cli/cf.dll seed
dotnet /app/cli/cf.dll embed
