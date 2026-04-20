import json
import os

ARQUIVO_JSON = "colheitas.json"

# ==================== MANIPULAÇÃO DE ARQUIVOS ====================

def salvar_json(colheitas: list) -> None:
    """Salva a lista de colheitas em arquivo JSON."""
    try:
        with open(ARQUIVO_JSON, "w", encoding="utf-8") as f:
            json.dump(colheitas, f, ensure_ascii=False, indent=4)
    except IOError as e:
        print(f"  ❌ Erro ao salvar arquivo JSON: {e}")


def carregar_json() -> list:
    """Carrega colheitas do arquivo JSON. Retorna lista vazia se não existir."""
    if not os.path.exists(ARQUIVO_JSON):
        return []
    try:
        with open(ARQUIVO_JSON, "r", encoding="utf-8") as f:
            dados = json.load(f)
            if isinstance(dados, list):
                return dados
            return []
    except (json.JSONDecodeError, IOError) as e:
        print(f"  ⚠️  Erro ao carregar JSON: {e}. Iniciando com lista vazia.")
        return []
