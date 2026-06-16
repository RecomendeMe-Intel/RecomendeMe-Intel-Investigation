"""
RecomendeMe Intelligence — Export Helper
Copia o projeto sem dados sensíveis para uma pasta limpa pronta para GitHub.
Chamado por export_github.sh.
"""

import sys
import os
import shutil

IGNORAR = {
    "data",
    "__pycache__",
    ".env",
    "assets/reports",
    "assets/prints",
    "assets/uploads",
    "assets/temp",
}

EXTENSOES_IGNORAR = {".db", ".db-shm", ".db-wal", ".pyc", ".pyo"}


def deve_ignorar(caminho_rel: str) -> bool:
    partes = caminho_rel.replace("\\", "/").split("/")
    for parte in partes:
        if parte in IGNORAR:
            return True
    _, ext = os.path.splitext(caminho_rel)
    if ext in EXTENSOES_IGNORAR:
        return True
    return False


def copiar_limpo(origem: str, destino: str):
    if os.path.exists(destino):
        print(f"⚠️  Pasta de destino já existe. Removendo: {destino}")
        shutil.rmtree(destino)

    os.makedirs(destino)
    copiados = 0
    ignorados = 0

    for raiz, dirs, arquivos in os.walk(origem):
        rel_raiz = os.path.relpath(raiz, origem)

        if deve_ignorar(rel_raiz):
            dirs.clear()
            ignorados += 1
            continue

        dirs[:] = [
            d for d in dirs
            if not deve_ignorar(os.path.join(rel_raiz, d).lstrip("./"))
        ]

        for arquivo in arquivos:
            rel_arquivo = os.path.join(rel_raiz, arquivo).lstrip("./")
            if deve_ignorar(rel_arquivo):
                ignorados += 1
                continue

            src_path = os.path.join(raiz, arquivo)
            dst_path = os.path.join(destino, rel_arquivo)
            os.makedirs(os.path.dirname(dst_path), exist_ok=True)
            shutil.copy2(src_path, dst_path)
            copiados += 1

    return copiados, ignorados


def main():
    if len(sys.argv) < 3:
        print("Uso: python3 _export_helper.py <origem> <destino>")
        sys.exit(1)

    origem = sys.argv[1]
    destino = sys.argv[2]

    print("📁 Copiando arquivos de código...")
    copiados, ignorados = copiar_limpo(origem, destino)

    print(f"   ✅ {copiados} arquivo(s) copiado(s)")
    print(f"   🚫 {ignorados} ignorado(s) (dados, cache, .db)")

    print()
    print("🔧 Inicializando repositório git limpo...")
    os.chdir(destino)
    os.system("git init -q")
    os.system("git add .")

    print()
    print("✅ Export concluído!")
    print()
    print("Próximos passos:")
    print("  1. Crie um repositório VAZIO no GitHub (sem README)")
    print("  2. Execute:")
    print()
    print(f"     cd {destino}")
    print('     git commit -m "feat: initial open source release"')
    print("     git remote add origin https://github.com/SEU_USUARIO/SEU_REPO.git")
    print("     git branch -M main")
    print("     git push -u origin main")
    print()
    print(f"⚠️  Seus dados em {origem}/data/ NÃO foram copiados.")
    print("    Eles continuam seguros no projeto original.")


if __name__ == "__main__":
    main()
