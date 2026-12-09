#!/usr/bin/env bash
set -euo pipefail

fixture=$(mktemp -d)
trap 'rm -rf "$fixture"' EXIT
mkdir -p "$fixture"/{tools/.ci,docs/ops,bcos-pbft,bcos-sealer,bcos-sync}
cp "$(dirname "$0")/check_log_events.sh" "$fixture/tools/.ci/"
cat > "$fixture/docs/ops/log-events.md" <<'EOF'
<!-- events -->
| `PBFT:FixtureEvent` |
| `SYNC:FixtureEvent` |
<!-- /events -->
EOF

printf '%s\n' 'LOG_DESC("^^^^ FixtureEvent");' > "$fixture/bcos-pbft/event.cpp"
printf '%s\n' 'LOG_DESC("FixtureEvent");' > "$fixture/bcos-sync/event.cpp"
bash "$fixture/tools/.ci/check_log_events.sh"

printf '%s\n' 'LOG_DESC("^^^^ FixtureEvent"); LOG_DESC("FixtureEvent");' > "$fixture/bcos-pbft/event.cpp"
if output=$(bash "$fixture/tools/.ci/check_log_events.sh" 2>&1); then
    echo 'Duplicate LOG_DESC occurrences on the same line passed the event check' >&2
    exit 1
fi
if [[ "$output" != *'FAIL PBFT:FixtureEvent: expected exactly 1 LOG_DESC, found 2'* ]]; then
    printf 'Unexpected diagnostic:\n%s\n' "$output" >&2
    exit 1
fi
