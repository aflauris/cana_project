import json
import os
from datetime import datetime
from database import conectar, criar_tabela, salvar_colheita_db, listar_colheitas_db
from arquivo import salvar_json, carregar_json

# ==================== FUNÇÕES / SUBALGORITMOS ====================

def calcular_perda(esperado: float, coletado: float) -> float:
    """Calcula o percentual de perda da colheita."""
    if esperado <= 0:
        return 0.0
    return ((esperado - coletado) / esperado) * 100

def classificar_perda(percentual: float, tipo_colheita: str) -> str:
    """Classifica o nível de perda com base no tipo de colheita."""
    if tipo_colheita == "manual":
        limite = 5.0
    else:
        limite = 15.0

    if percentual <= 0:
        return "✅ SEM PERDA"
    elif percentual <= limite * 0.5:
        return "✅ PERDA ACEITÁVEL"
    elif percentual <= limite:
        return "⚠️  PERDA MODERADA"
    else:
        return "🚨 PERDA CRÍTICA"

def validar_float(mensagem: str) -> float:
    """Valida entrada numérica decimal do usuário."""
    while True:
        try:
            valor = float(input(mensagem))
            if valor < 0:
                print("  ❌ Digite um valor positivo.")
                continue
            return valor
        except ValueError:
            print("  ❌ Entrada inválida. Digite um número (ex: 120.5).")

def validar_opcao(mensagem: str, opcoes: list) -> str:
    """Valida se a opção digitada está entre as permitidas."""
    while True:
        valor = input(mensagem).strip().lower()
        if valor in opcoes:
            return valor
        print(f"  ❌ Opção inválida. Escolha entre: {', '.join(opcoes)}")

def validar_texto(mensagem: str) -> str:
    """Valida entrada de texto não vazia."""
    while True:
        valor = input(mensagem).strip()
        if valor:
            return valor
        print("  ❌ Campo obrigatório. Digite um valor.")

# ==================== FUNCIONALIDADES ====================

def cadastrar_colheita(colheitas: list) -> list:
    """Cadastra uma nova colheita e retorna a lista atualizada."""
    print("\n" + "="*50)
    print("       CADASTRO DE COLHEITA")
    print("="*50)

    talhao      = validar_texto("  Identificação do talhão (ex: T-01): ")
    tipo        = validar_opcao("  Tipo de colheita (manual/mecanica): ", ["manual", "mecanica"])
    esperado    = validar_float("  Produção esperada (toneladas): ")
    coletado    = validar_float("  Produção coletada (toneladas): ")

    if coletado > esperado:
        print("  ⚠️  Atenção: coletado maior que esperado. Verifique os dados.")
        confirmar = validar_opcao("  Confirmar mesmo assim? (s/n): ", ["s", "n"])
        if confirmar == "n":
            print("  Cadastro cancelado.")
            return colheitas

    perda_pct   = calcular_perda(esperado, coletado)
    status      = classificar_perda(perda_pct, tipo)
    data_hoje   = datetime.now().strftime("%d/%m/%Y %H:%M")

    colheita = {
        "talhao":    talhao.upper(),
        "tipo":      tipo,
        "esperado":  esperado,
        "coletado":  coletado,
        "perda_ton": round(esperado - coletado, 2),
        "perda_pct": round(perda_pct, 2),
        "status":    status,
        "data":      data_hoje
    }

    colheitas.append(colheita)

    # Salva no JSON e no banco
    salvar_json(colheitas)
    conn = conectar()
    if conn:
        salvar_colheita_db(conn, colheita)
        conn.close()

    print("\n  ✅ Colheita cadastrada com sucesso!")
    print(f"  📊 Perda calculada: {perda_pct:.2f}% — {status}")
    return colheitas


def listar_colheitas(colheitas: list) -> None:
    """Exibe todas as colheitas registradas."""
    print("\n" + "="*50)
    print("       HISTÓRICO DE COLHEITAS")
    print("="*50)

    if not colheitas:
        print("  Nenhuma colheita registrada ainda.")
        return

    for i, c in enumerate(colheitas, 1):
        print(f"\n  [{i}] Talhão: {c['talhao']}  |  Data: {c['data']}")
        print(f"      Tipo:     {c['tipo'].capitalize()}")
        print(f"      Esperado: {c['esperado']} t  |  Coletado: {c['coletado']} t")
        print(f"      Perda:    {c['perda_ton']} t ({c['perda_pct']}%)")
        print(f"      Status:   {c['status']}")
        print("  " + "-"*44)


def resumo_geral(colheitas: list) -> None:
    """Exibe um resumo estatístico de todas as colheitas."""
    print("\n" + "="*50)
    print("       RESUMO GERAL DA SAFRA")
    print("="*50)

    if not colheitas:
        print("  Nenhuma colheita para resumir.")
        return

    total_esperado = sum(c["esperado"] for c in colheitas)
    total_coletado = sum(c["coletado"] for c in colheitas)
    total_perda    = sum(c["perda_ton"] for c in colheitas)
    media_perda    = sum(c["perda_pct"] for c in colheitas) / len(colheitas)

    criticas = [c for c in colheitas if "CRÍTICA" in c["status"]]

    print(f"\n  Total de registros : {len(colheitas)}")
    print(f"  Total esperado     : {total_esperado:.2f} t")
    print(f"  Total coletado     : {total_coletado:.2f} t")
    print(f"  Total perdido      : {total_perda:.2f} t")
    print(f"  Média de perda     : {media_perda:.2f}%")
    print(f"  Colheitas críticas : {len(criticas)}")

    if criticas:
        print("\n  🚨 Talhões com perda crítica:")
        for c in criticas:
            print(f"     - {c['talhao']} ({c['perda_pct']}%) em {c['data']}")


def sincronizar_banco(colheitas: list) -> None:
    """Busca registros do banco Oracle e exibe."""
    print("\n" + "="*50)
    print("       DADOS DO BANCO ORACLE")
    print("="*50)

    conn = conectar()
    if not conn:
        print("  ❌ Não foi possível conectar ao banco.")
        return

    registros = listar_colheitas_db(conn)
    conn.close()

    if not registros:
        print("  Nenhum registro no banco ainda.")
        return

    print(f"\n  {len(registros)} registro(s) encontrado(s) no banco:\n")
    for r in registros:
        print(f"  Talhão: {r[1]}  |  Tipo: {r[2]}  |  Perda: {r[6]}%  |  Status: {r[7]}")


# ==================== MENU PRINCIPAL ====================

def menu() -> None:
    """Menu principal do sistema."""
    # Carrega dados existentes do JSON
    colheitas = carregar_json()

    # Garante tabela criada no Oracle
    conn = conectar()
    if conn:
        criar_tabela(conn)
        conn.close()

    while True:
        print("\n" + "="*50)
        print("   🌾 SISTEMA DE CONTROLE DE COLHEITA DE CANA")
        print("="*50)
        print("  [1] Cadastrar colheita")
        print("  [2] Listar colheitas")
        print("  [3] Resumo geral da safra")
        print("  [4] Ver dados do banco Oracle")
        print("  [0] Sair")
        print("="*50)

        opcao = validar_opcao("  Escolha uma opção: ", ["0", "1", "2", "3", "4"])

        if opcao == "1":
            colheitas = cadastrar_colheita(colheitas)
        elif opcao == "2":
            listar_colheitas(colheitas)
        elif opcao == "3":
            resumo_geral(colheitas)
        elif opcao == "4":
            sincronizar_banco(colheitas)
        elif opcao == "0":
            print("\n  👋 Encerrando o sistema. Até logo!\n")
            break


if __name__ == "__main__":
    menu()
