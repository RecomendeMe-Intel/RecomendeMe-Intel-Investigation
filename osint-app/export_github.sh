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

DEST="../recomendeme-intelligence-opensource"
SRC="$(cd "$(dirname "$0")" && pwd)"

echo "⚡ RecomendeMe Intelligence — Export Open Source"
echo "================================================="
echo "Origem:  $SRC"
echo "Destino: $DEST"
echo ""

# Remove destino anterior se existir
if [ -d "$DEST" ]; then
    echo "⚠️  Pasta de destino já existe. Removendo..."
    rm -rf "$DEST"
fi

mkdir -p "$DEST"

echo "📁 Copiando arquivos de código..."

# Copia tudo EXCETO dados sensíveis
rsync -av \
    --exclude='data/*.db' \
    --exclude='data/*.db-shm' \
    --exclude='data/*.db-wal' \
    --exclude='__pycache__/' \
    --exclude='*.pyc' \
    --exclude='*.pyo' \
    --exclude='assets/reports/' \
    --exclude='assets/prints/' \
    --exclude='assets/uploads/' \
    --exclude='assets/temp/' \
    --exclude='.env' \
    "$SRC/" "$DEST/"

echo ""
echo "🔧 Inicializando repositório git limpo..."
cd "$DEST"
git init
git add .

echo ""
echo "✅ Export concluído!"
echo ""
echo "Próximos passos:"
echo "  1. Crie um repositório vazio no GitHub"
echo "  2. Execute os comandos abaixo:"
echo ""
echo "     cd $DEST"
echo "     git commit -m 'feat: initial open source release'"
echo "     git remote add origin https://github.com/SEU_USUARIO/SEU_REPO.git"
echo "     git push -u origin main"
echo ""
echo "⚠️  Seus dados em $SRC/data/ NÃO foram copiados."
echo "    Eles continuam seguros no projeto original."
