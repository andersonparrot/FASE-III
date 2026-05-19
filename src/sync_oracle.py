import pandas as pd
import oracledb
import time
import os

# ==========================================
# CSV
# ==========================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CSV_PATH = os.path.join(BASE_DIR, "base_agro.csv")

# ==========================================
# ORACLE
# ==========================================

ORACLE_CONFIG = {
    "user": "RM573950",
    "password": "110699",
    "dsn": "oracle.fiap.com.br:1521/ORCL"
}

def conectar():
    return oracledb.connect(
        user=ORACLE_CONFIG["user"],
        password=ORACLE_CONFIG["password"],
        dsn=ORACLE_CONFIG["dsn"]
    )

conn = conectar()
cursor = conn.cursor()

# ==========================================
# INSERT LIMPO E TIPADO
# ==========================================

def inserir_lote(df):

    sql = """
    INSERT INTO AGRO_SENSOR (
        data_hora,
        umidade,
        ph,
        nitrogenio,
        fosforo,
        potassio,
        chuva_prevista,
        irrigacao
    ) VALUES (
        TO_TIMESTAMP(:1, 'YYYY-MM-DD HH24:MI:SS'),
        :2, :3, :4, :5, :6, :7, :8
    )
    """

    df = df.copy()

    # limpeza forte (ESSENCIAL)
    df["data_hora"] = pd.to_datetime(df["data_hora"], errors="coerce")
    df = df.dropna(subset=["data_hora"])

    df = df.fillna(0)

    dados = []

    for _, row in df.iterrows():

        dados.append((
            row["data_hora"].strftime("%Y-%m-%d %H:%M:%S"),
            float(row["umidade"]),
            float(row["ph"]),
            int(row["nitrogenio"]),
            int(row["fosforo"]),
            int(row["potassio"]),
            int(row["chuva_prevista"]),
            int(row["irrigacao"])
        ))

    cursor.executemany(sql, dados)
    conn.commit()

# ==========================================
# MONITORAMENTO
# ==========================================

print("🔄 Sync CSV → Oracle iniciado...")

ultimo_tamanho = 0

while True:

    try:

        if not os.path.exists(CSV_PATH):
            print("❌ CSV não encontrado")
            time.sleep(5)
            continue

        df = pd.read_csv(CSV_PATH)

        if df.empty:
            time.sleep(5)
            continue

        # garante consistência de tipos
        df = df.sort_values("data_hora")

        if len(df) > ultimo_tamanho:

            novos = df.iloc[ultimo_tamanho:].copy()

            inserir_lote(novos)

            print(f"✅ {len(novos)} registros inseridos corretamente no Oracle")

            ultimo_tamanho = len(df)

    except Exception as e:
        print("❌ ERRO REAL ORACLE:")
        print(e)

        try:
            conn = conectar()
            cursor = conn.cursor()
        except:
            pass

    except Exception as e:
        print("❌ Erro:", e)

    time.sleep(5)