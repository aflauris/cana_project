# 🌾 Sistema de Controle de Colheita de Cana-de-Açúcar

## Problema Abordado

O Brasil é o maior produtor mundial de cana-de-açúcar, colhendo cerca de **620 milhões de toneladas por safra**. Porém, as perdas na colheita mecânica chegam a **15%** da produção, gerando prejuízos de até R$ 20 milhões ao ano só no estado de São Paulo.

Este sistema foi desenvolvido para ajudar produtores rurais a **monitorar e controlar as perdas em cada talhão (área de plantio)**, permitindo uma tomada de decisão mais precisa e eficiente.

---

## Funcionalidades

- **Cadastrar colheita** — registra os dados de produção por talhão (esperado x coletado)
- **Calcular perda automaticamente** — em toneladas e percentual
- **Alertar colheitas críticas** — baseado nos limites: 5% (manual) e 15% (mecânica)
- **Listar histórico** — todas as colheitas registradas com seus status
- **Resumo geral da safra** — totais, médias e talhões críticos
- **Persistência dupla** — dados salvos em JSON (local) e Oracle (banco)

---

## Conteúdos Aplicados (Capítulos 3 ao 6)

| Conteúdo | Onde foi aplicado |
|---|---|
| **Funções com parâmetros** | `calcular_perda()`, `classificar_perda()`, `validar_float()`, etc. |
| **Listas e Dicionários** | Lista de colheitas; cada colheita é um dicionário |
| **Tuplas** | Retorno de dados do banco Oracle (fetchall) |
| **Arquivos JSON** | `arquivo.py` — salvar e carregar colheitas localmente |
| **Banco de dados Oracle** | `database.py` — conexão, criação de tabela, insert e select |

---

## Como Executar

### 1. Instalar dependências

```bash
pip install oracledb
```

### 2. Configurar o banco Oracle

Edite o arquivo `database.py` e preencha:

```python
DB_USER     = "seu_usuario"
DB_PASSWORD = "sua_senha"
DB_DSN      = "localhost:1521/XEPDB1"
```

> ⚠️ Se o banco não estiver disponível, o sistema continua funcionando normalmente usando apenas o arquivo JSON local.

### 3. Executar

```bash
python main.py
```

---

## Estrutura do Projeto

```
cana_project/
│
├── main.py       # Menu principal, funções de negócio e validações
├── database.py   # Conexão e operações com Oracle
├── arquivo.py    # Leitura e escrita de arquivo JSON
├── colheitas.json  # Gerado automaticamente ao cadastrar
└── README.md
```

---

## Exemplo de Uso

```
==================================================
   🌾 SISTEMA DE CONTROLE DE COLHEITA DE CANA
==================================================
  [1] Cadastrar colheita
  [2] Listar colheitas
  [3] Resumo geral da safra
  [4] Ver dados do banco Oracle
  [0] Sair
```

Ao cadastrar uma colheita com 10% de perda em colheita mecânica:
```
  ✅ Colheita cadastrada com sucesso!
  📊 Perda calculada: 10.00% — ⚠️  PERDA MODERADA
```

Se a perda ultrapassar o limite:
```
  📊 Perda calculada: 18.50% — 🚨 PERDA CRÍTICA
```

---

## Integrante

- Ana Flora Lauris — RM572202
