import serial
import pandas as pd
from datetime import datetime
import os
import re

# ==========================================
# CONFIGURAÇÃO SERIAL
# ==========================================

PORTA = 'COM3'
BAUDRATE = 115200

# ==========================================
# CSV
# ==========================================

PASTA = 'src'
ARQUIVO_CSV = os.path.join(PASTA, 'base_agro.csv')

os.makedirs(PASTA, exist_ok=True)

# ==========================================
# CRIAR CSV SE NÃO EXISTIR
# ==========================================

if not os.path.exists(ARQUIVO_CSV):
    df = pd.DataFrame(columns=[
        'data_hora',
        'umidade',
        'ph',
        'nitrogenio',
        'fosforo',
        'potassio',
        'chuva_prevista',
        'irrigacao'
    ])
    df.to_csv(ARQUIVO_CSV, index=False)

# ==========================================
# SERIAL
# ==========================================

print("Conectando ao ESP32...")
ser = serial.Serial(PORTA, BAUDRATE, timeout=1)
print("Capturando dados...\n")

# ==========================================
# BUFFER GLOBAL
# ==========================================

dados = {
    'umidade': None,
    'ph': None,
    'nitrogenio': None,
    'fosforo': None,
    'potassio': None,
    'chuva_prevista': None,
    'irrigacao': None
}

# ==========================================
# FUNÇÃO DE SALVAMENTO
# ==========================================

def salvar(registro):

    df = pd.DataFrame([registro])

    df.to_csv(
        ARQUIVO_CSV,
        mode='a',
        header=False,
        index=False
    )

    print("✅ REGISTRO SALVO:", registro)

# ==========================================
# LOOP PRINCIPAL
# ==========================================

while True:

    try:
        linha = ser.readline().decode('utf-8').strip()

        if not linha:
            continue

        print(linha)

        # =========================
        # SENSOR NPK
        # =========================

        if linha.startswith('N:'):
            dados['nitrogenio'] = 1 if 'OK' in linha else 0

        elif linha.startswith('P:'):
            dados['fosforo'] = 1 if 'OK' in linha else 0

        elif linha.startswith('K:'):
            dados['potassio'] = 1 if 'OK' in linha else 0

        # =========================
        # PH
        # =========================

        elif linha.startswith('pH:'):
            valor = re.findall(r'[-+]?\d*\.\d+|\d+', linha)
            if valor:
                dados['ph'] = float(valor[0])

        # =========================
        # UMIDADE
        # =========================

        elif linha.startswith('Umidade:'):
            valor = re.findall(r'[-+]?\d*\.\d+|\d+', linha)
            if valor:
                dados['umidade'] = float(valor[0])

        # =========================
        # CHUVA
        # =========================

        elif 'Chuva prevista:' in linha:
            dados['chuva_prevista'] = 1 if 'SIM' in linha else 0

        # =========================
        # IRRIGAÇÃO = PONTO DE SALVAMENTO
        # =========================

        elif 'IRRIGANDO' in linha or 'NAO IRRIGAR' in linha:

            dados['irrigacao'] = 1 if 'IRRIGANDO' in linha else 0

            # só salva se TODOS os dados existirem
            if None in dados.values():
                print("⚠️ Dados incompletos, ignorando registro")
                continue

            registro = {
                'data_hora': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                'umidade': dados['umidade'],
                'ph': dados['ph'],
                'nitrogenio': dados['nitrogenio'],
                'fosforo': dados['fosforo'],
                'potassio': dados['potassio'],
                'chuva_prevista': dados['chuva_prevista'],
                'irrigacao': dados['irrigacao']
            }

            salvar(registro)

    except KeyboardInterrupt:
        print("\nEncerrado pelo usuário.")
        break

    except Exception as e:
        print("Erro:", e)