# 🌱 FarmTech Solutions — Sistema de Irrigação Inteligente

> Projeto acadêmico desenvolvido para a FIAP — Fase 3  
> Integração de IoT, Machine Learning e Banco de Dados para gestão agrícola inteligente

---

## 📋 Visão Geral

O **FarmTech Solutions** é um sistema completo de monitoramento e irrigação agrícola inteligente que combina:

- **Hardware embarcado** (ESP32) para leitura de sensores em campo
- **Captura e persistência** de dados em CSV em tempo real
- **Sincronização automática** com banco de dados Oracle
- **Dashboard analítico** com visualizações e modelos de Machine Learning

O sistema coleta dados de umidade do solo, pH, presença de nutrientes (N, P, K) e previsão de chuva para decidir automaticamente se a irrigação deve ser acionada.

---

## 🗂️ Estrutura do Projeto

```
FIAP_3/
├── farmtech.ino           # Firmware do ESP32 (Arduino/C++)
├── captura_farmtech.py    # Captura serial e geração do CSV
├── sync_oracle.py         # Sincronização CSV → Oracle Database
├── dashboard.py           # Dashboard analítico com ML
├── base_agro.csv          # Base de dados gerada pelo sistema
├── diagram.json           # Diagrama do circuito (Wokwi)
├── CIRCUITO_print.png     # Imagem do circuito montado
└── README.md              # Este arquivo
```

---

## ⚙️ Componentes e Tecnologias

### Hardware (ESP32)
| Componente | Função | Pino |
|---|---|---|
| DHT22 | Leitura de umidade | GPIO 27 |
| LDR (Fotoresistor) | Simulação de pH do solo | GPIO 34 |
| Botão N | Presença de Nitrogênio | GPIO 12 |
| Botão P | Presença de Fósforo | GPIO 13 |
| Botão K | Presença de Potássio | GPIO 14 |
| Módulo Relé | Acionamento da bomba d'água | GPIO 26 |

### Software
| Arquivo | Tecnologia | Função |
|---|---|---|
| `farmtech.ino` | C++ / Arduino | Firmware embarcado |
| `captura_farmtech.py` | Python / PySerial | Captura serial → CSV |
| `sync_oracle.py` | Python / oracledb | Persistência no Oracle |
| `dashboard.py` | Python / Tkinter / Sklearn | Dashboard + ML |

---

## 🔌 Circuito — `farmtech.ino`

O firmware roda no **ESP32 DevKit C v4** e realiza leituras a cada 2 segundos:

1. **Botões (N, P, K)**: simulam sensores de nutrientes do solo via `INPUT_PULLUP`. Pressionado = nutriente presente.
2. **LDR**: lê valor analógico (0–4095) e converte para escala de pH (0–14).
3. **DHT22**: lê a umidade relativa do ar/solo.
4. **Previsão de chuva**: recebida via porta Serial (`'1'` = chuva prevista, `'0'` = sem chuva).

### Lógica de Irrigação

A bomba é acionada **somente** quando **todas** as condições abaixo são verdadeiras:

```
umidade <= 40%
pH entre 5.5 e 7.5
N, P e K presentes
Sem previsão de chuva
```

A decisão é transmitida via Serial como `IRRIGANDO...` ou `NAO IRRIGAR`.

---

## 📡 Captura de Dados — `captura_farmtech.py`

Este script conecta ao ESP32 via porta serial e interpreta as mensagens enviadas pelo firmware.

ARQUIVO_CSV = 'base_agro.csv'


### Funcionamento
- Lê linha a linha a saída serial do ESP32
- Identifica cada variável pelo prefixo (`N:`, `P:`, `K:`, `pH:`, `Umidade:`, etc.)
- Ao detectar a decisão de irrigação (`IRRIGANDO` ou `NAO IRRIGAR`), monta um registro com timestamp e salva no CSV

### Estrutura do CSV gerado
```
data_hora, umidade, ph, nitrogenio, fosforo, potassio, chuva_prevista, irrigacao
```

---

## 🗄️ Sincronização Oracle — `sync_oracle.py`

Monitora o CSV em tempo real e envia novos registros automaticamente para o banco de dados Oracle da FIAP.

### Configuração
```python
ORACLE_CONFIG = {
    "user": "RM573950",
    "password": "110699",
    "dsn": "oracle.fiap.com.br:1521/ORCL"
}
```

### Funcionamento
- A cada 5 segundos, relê o CSV e verifica se há linhas novas (comparando com o tamanho anterior)
- Insere apenas os registros novos na tabela `AGRO_SENSOR` do Oracle
- Confirma cada inserção com `commit`

### Tabela Oracle esperada
```sql
CREATE TABLE AGRO_SENSOR (
    data_hora      TIMESTAMP,
    umidade        NUMBER,
    ph             NUMBER,
    nitrogenio     NUMBER,
    fosforo        NUMBER,
    potassio       NUMBER,
    chuva_prevista NUMBER,
    irrigacao      NUMBER
);
```

---

## 📊 Dashboard Analítico — `dashboard.py`

Interface gráfica desktop construída com **Tkinter** e integração com **Matplotlib**, **Seaborn** e **Scikit-learn**.

### Configuração
```python
CSV_PATH = r"C:\Users\parrot\Downloads\FIAP_3\base_agro.csv"
```

### Funcionalidades

| Botão | Descrição |
|---|---|
| 📊 Distribuição | Contagem de registros por cultura (countplot) |
| 🌡 Temperatura | Boxplot de temperatura por cultura |
| 💧 Umidade | Boxplot de umidade por cultura |
| 🌧 Chuva | Boxplot de precipitação por cultura |
| 🧪 Correlação | Heatmap de correlação entre variáveis numéricas |
| 🌱 NPK | Gráfico de barras com totais de N, P e K |
| 📈 Estatísticas | Tabela com `describe()` do dataset |
| 🌾 Perfil Ideal | Médias por cultura (agrupamento por label) |
| 🤖 Machine Learning | Treina e compara 5 modelos de classificação |

### Modelos de Machine Learning avaliados

O sistema treina automaticamente os seguintes classificadores com **80/20 split** e **StandardScaler**:

- Decision Tree
- Random Forest
- KNN (K-Nearest Neighbors)
- SVM (Support Vector Machine)
- Logistic Regression

Os resultados de acurácia são exibidos em uma tabela interativa dentro do dashboard.

## 👤 Autor

**Anderson Parrot**  
Projeto acadêmico — FIAP, Fase 3  
Análise e Desenvolvimento de Sistemas
