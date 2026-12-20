#!/usr/bin/env bash
# Build the showcase state: sync all 270 page.json details, refresh the 1,620 micro-tasks,
# generate initial META-02 T3 receipts, copy docs/ summaries, and push to GitHub.
set -euo pipefail

USER_HANDLE="${1:-liubendou}"
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

if [ -f .venv/bin/activate ]; then
  # shellcheck disable=SC1091
  source .venv/bin/activate
fi
export PATH="$PWD/.local/bin:$PATH"

echo "[1/5] Syncing catalog index & all 270 conjecture page.json details..."
conjecture-lab catalog sync
conjecture-lab catalog sync-details --concurrency 6

echo "[2/5] Generating Opportunity Map & Blind-Spot Resonance graph..."
conjecture-lab catalog opportunities
conjecture-lab resonance --min-score 0.22 --top-edges 220

echo "[3/5] Refreshing 1,620 micro-tasks with live lab_status & META tracks..."
conjecture-lab net init --steward "$USER_HANDLE"

echo "[4/5] Running data-ready T3_dnds_phylo showcase receipts (PRJ >= 2)..."
for id in 284 138 258 68 257 300; do
  conjecture-lab net run --task "conj_${id}__T3_dnds_phylo" --user "$USER_HANDLE" || true
done
conjecture-lab net verify --all
conjecture-lab net ledger
conjecture-lab observatory build

echo "[5/5] Copying public snapshots to docs/..."
mkdir -p docs
cp data/runs/opportunity/OPPORTUNITY_MAP.md docs/OPPORTUNITY_MAP.md
cp data/runs/resonance/RESONANCE.md docs/RESONANCE.md

echo ""
echo "Done! Review git status and push:"
echo "  git add -A && git commit -m 'data(network): 270-conjecture opportunity map, META-06 alignment & 6 SUPPORT T3 receipts' && git push origin main"
