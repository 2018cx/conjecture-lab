#!/usr/bin/env bash
# Run exported Boltz-2 YAML jobs on a 24GB+ cloud GPU (RunPod / Modal / Lambda / A100 / L40S / RTX 4090).
# Usage: bash scripts/run_boltz2_cloud.sh <cloud_jobs_dir> [out_dir]
set -euo pipefail

JOBS_DIR="${1:?Usage: $0 <cloud_jobs_dir> [out_dir]}"
OUT_DIR="${2:-${JOBS_DIR}_results}"
mkdir -p "$OUT_DIR"

if ! command -v boltz >/dev/null 2>&1; then
  echo "boltz not found. Installing boltz[cuda]..."
  pip install -U "boltz[cuda]"
fi

shopt -s nullglob
YAMLS=("$JOBS_DIR"/*.boltz2.yaml)
if [ ${#YAMLS[@]} -eq 0 ]; then
  echo "No *.boltz2.yaml files found in $JOBS_DIR"
  exit 1
fi

for y in "${YAMLS[@]}"; do
  name="$(basename "$y" .boltz2.yaml)"
  echo "=== Running Boltz-2 for $name ==="
  boltz predict "$y" \
    --out_dir "$OUT_DIR/$name" \
    --use_msa_server \
    --diffusion_samples 3 \
    --recycling_steps 5
done

echo "Done! Results saved under $OUT_DIR"
echo "Copy ipTM / pLDDT / affinity values back into your AuditInput JSON external_structure_metrics and rerun audit."
