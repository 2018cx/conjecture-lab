#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PREFIX="$ROOT/.local"
mkdir -p "$PREFIX/bin" "$PREFIX/mamba" "$ROOT/vendor"

echo "[1/3] Cloning/building anthropics/via-align..."
if [ ! -d "$ROOT/vendor/via-align" ]; then
  git clone --depth 1 https://github.com/anthropics/via-align.git "$ROOT/vendor/via-align"
fi
if [ ! -x "$PREFIX/bin/via-align" ]; then
  make -C "$ROOT/vendor/via-align" -j"$(nproc)" install PREFIX="$PREFIX"
else
  echo "  via-align already installed at $PREFIX/bin/via-align"
fi

echo "[2/3] Ensuring mkdssp (>= 4.3) without root..."
if ! command -v mkdssp >/dev/null 2>&1 && [ ! -x "$PREFIX/bin/mkdssp" ]; then
  if [ ! -x "$PREFIX/bin/micromamba" ]; then
    curl -Ls https://micro.mamba.pm/api/micromamba/linux-64/latest \
      | tar -xvj -C "$PREFIX/bin" --strip-components=1 bin/micromamba
  fi
  "$PREFIX/bin/micromamba" create -y -r "$PREFIX/mamba" -p "$PREFIX/mamba/envs/bio" -c conda-forge dssp
  ln -sf "$PREFIX/mamba/envs/bio/bin/mkdssp" "$PREFIX/bin/mkdssp"
else
  echo "  mkdssp already available."
fi

echo "[3/3] Checking via-align version..."
PATH="$PREFIX/bin:$PATH" "$PREFIX/bin/via-align" version

echo ""
echo "Optional: to install mmseqs2 / foldseek / viennarna into the same bio env:"
echo "  $PREFIX/bin/micromamba install -y -r $PREFIX/mamba -p $PREFIX/mamba/envs/bio -c conda-forge -c bioconda mmseqs2 foldseek viennarna"
