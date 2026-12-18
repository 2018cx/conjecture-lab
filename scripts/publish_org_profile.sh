#!/usr/bin/env bash
# Publish org-profile/ as the GitHub Organization's public `.github` homepage repository.
# Usage: bash scripts/publish_org_profile.sh <org-name>
set -euo pipefail

ORG="${1:?Usage: $0 <org-name>}"
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SRC="$ROOT/org-profile"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

cp -r "$SRC/profile" "$TMP/profile"
cp "$ROOT/CODE_OF_CONDUCT.md" "$TMP/CODE_OF_CONDUCT.md"
cp "$ROOT/SECURITY.md" "$TMP/SECURITY.md"

cd "$TMP"
git init -q
git branch -M main
git add .
git commit -q -m "chore: publish LBD organization profile & community health files"

if gh repo view "${ORG}/.github" >/dev/null 2>&1; then
  git remote add origin "git@github.com:${ORG}/.github.git"
  git push -u origin main --force
else
  gh repo create "${ORG}/.github" \
    --public \
    --description "Public organization profile and community health files for LBD Research." \
    --source=. \
    --remote=origin \
    --push
fi

echo "Published organization homepage at https://github.com/${ORG}"
