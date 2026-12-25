#!/usr/bin/env bash
set -euo pipefail

REPO="${1:-hcdangan/bidabida}"
BRANCH="${2:-main}"

if ! gh auth status >/dev/null 2>&1; then
  echo "gh is not authenticated. Run: gh auth login" >&2
  exit 1
fi

PAYLOAD="$(mktemp)"
trap 'rm -f "$PAYLOAD"' EXIT

cat > "$PAYLOAD" <<'JSON'
{
  "required_status_checks": {
    "strict": true,
    "contexts": [
      "lint",
      "format",
      "types",
      "unit",
      "integration",
      "e2e",
      "spec",
      "lock",
      "secrets",
      "build"
    ]
  },
  "enforce_admins": false,
  "required_pull_request_reviews": null,
  "required_linear_history": false,
  "allow_force_pushes": false,
  "allow_deletions": false,
  "block_creations": false,
  "required_conversation_resolution": true,
  "lock_branch": false,
  "allow_fork_syncing": true
}
JSON

echo "Applying branch protection to $REPO/$BRANCH ..."
gh api -X PUT "repos/$REPO/branches/$BRANCH/protection" --input "$PAYLOAD"
echo "Done. Verify at https://github.com/$REPO/settings/branches"
