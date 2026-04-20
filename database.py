import oracledb

# ==================== CONFIGURAÇÕES DO BANCO ====================

DB_USER     = "rm572202"
DB_PASSWORD = "170594"
DB_DSN      = "oracle.fiap.com.br:1521/orcl"

# ==================== CONEXÃO ====================

def conectar():
    """Conecta ao banco Oracle e retorna a conexão. Retorna None se falhar."""
    try:
        conn = oracledb.connect(user=DB_USER, password=DB_PASSWORD, dsn=DB_DSN)
        return conn
    except Exception:
        return None

# ==================== ESTRUTURA DA TABELA ====================

def criar_tabela(conn) -> None:
    """Cria a tabela de colheitas se não existir."""
    sql = """
        BEGIN
            EXECUTE IMMEDIATE '
                CREATE TABLE colheitas (
                    id          NUMBER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
                    talhao      VARCHAR2(20)  NOT NULL,
                    tipo        VARCHAR2(10)  NOT NULL,
                    esperado    NUMBER(10,2)  NOT NULL,
                    coletado    NUMBER(10,2)  NOT NULL,
                    perda_ton   NUMBER(10,2),
                    perda_pct   NUMBER(5,2),
                    status      VARCHAR2(30),
                    data_reg    VARCHAR2(20)
                )
            ';
        EXCEPTION
            WHEN OTHERS THEN
                IF SQLCODE != -955 THEN RAISE; END IF;
        END;
    """
    try:
        cursor = conn.cursor()
        cursor.execute(sql)
        conn.commit()
        cursor.close()
    except oracledb.DatabaseError as e:
        print(f"  ❌ Erro ao criar tabela: {e}")

# ==================== OPERAÇÕES ====================

def salvar_colheita_db(conn, colheita: dict) -> None:
    """Insere um registro de colheita no banco Oracle."""
    sql = """
        INSERT INTO colheitas
            (talhao, tipo, esperado, coletado, perda_ton, perda_pct, status, data_reg)
        VALUES
            (:talhao, :tipo, :esperado, :coletado, :perda_ton, :perda_pct, :status, :data)
    """
    try:
        cursor = conn.cursor()
        cursor.execute(sql, {
            "talhao":    colheita["talhao"],
            "tipo":      colheita["tipo"],
            "esperado":  colheita["esperado"],
            "coletado":  colheita["coletado"],
            "perda_ton": colheita["perda_ton"],
            "perda_pct": colheita["perda_pct"],
            "status":    colheita["status"],
            "data":      colheita["data"]
        })
        conn.commit()
        cursor.close()
    except oracledb.DatabaseError as e:
        print(f"  ❌ Erro ao salvar no banco: {e}")


def listar_colheitas_db(conn) -> list:
    """Retorna todos os registros de colheita do banco Oracle."""
    sql = "SELECT * FROM colheitas ORDER BY id DESC"
    try:
        cursor = conn.cursor()
        cursor.execute(sql)
        registros = cursor.fetchall()
        cursor.close()
        return registros
    except oracledb.DatabaseError as e:
        print(f"  ❌ Erro ao consultar banco: {e}")
        return []
