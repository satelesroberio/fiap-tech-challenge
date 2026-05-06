#!/usr/bin/env bash
# Baixa o Brazilian E-Commerce Public Dataset by Olist via Kaggle CLI.
# Pré-requisito: ~/.kaggle/kaggle.json com permissões 600.

set -euo pipefail

DEST="$(cd "$(dirname "$0")/.." && pwd)/data/raw"
mkdir -p "$DEST"

if ! command -v kaggle >/dev/null 2>&1; then
  KAGGLE_BIN="$HOME/Library/Python/3.11/bin/kaggle"
  if [[ -x "$KAGGLE_BIN" ]]; then
    export PATH="$HOME/Library/Python/3.11/bin:$PATH"
  else
    echo "[ERRO] Kaggle CLI não encontrado. Rode: pip install kaggle" >&2
    exit 1
  fi
fi

if [[ ! -f "$HOME/.kaggle/kaggle.json" ]]; then
  echo "[ERRO] ~/.kaggle/kaggle.json não encontrado." >&2
  echo "  Acesse https://www.kaggle.com/settings -> API -> Create New Token" >&2
  exit 1
fi

echo "[INFO] Baixando dataset olistbr/brazilian-ecommerce em $DEST"
kaggle datasets download -d olistbr/brazilian-ecommerce -p "$DEST" --unzip

echo "[OK] Arquivos baixados:"
ls -la "$DEST"
