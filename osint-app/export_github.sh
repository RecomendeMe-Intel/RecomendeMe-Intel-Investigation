#!/bin/bash
# ──────────────────────────────────────────────────────────────────────────
# RecomendeMe Intelligence — Export Limpo para GitHub
# Gera uma cópia do projeto SEM dados sensíveis, pronta para git push.
#
# USO:
#   chmod +x export_github.sh
#   ./export_github.sh
#
# O resultado será criado em: ../recomendeme-intelligence-opensource/
# ──────────────────────────────────────────────────────────────────────────

set -e

SRC="$(cd "$(dirname "$0")" && pwd)"
DEST="$(dirname "$SRC")/recomendeme-intelligence-opensource"

echo "⚡ RecomendeMe Intelligence — Export Open Source"
echo "================================================="
echo "Origem:  $SRC"
echo "Destino: $DEST"
echo ""

python3 "$SRC/_export_helper.py" "$SRC" "$DEST"
