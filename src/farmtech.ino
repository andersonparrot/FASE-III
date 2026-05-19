#include "DHT.h"

// ---------------------- CONFIGURAÇÃO ----------------------
#define DHTPIN 27
#define DHTTYPE DHT22

DHT dht(DHTPIN, DHTTYPE);

// Botões NPK
int pinN = 12;
int pinP = 13;
int pinK = 14;

// LDR (pH)
int pinLDR = 34;

// Relé (bomba)
int rele = 26;

// Variável de chuva
int previsaoChuva = 0;

// ---------------------- SETUP ----------------------
void setup() {
  Serial.begin(115200);
  Serial.println("🌱 Sistema de Irrigacao Inteligente - FarmTech");

  pinMode(pinN, INPUT_PULLUP);
  pinMode(pinP, INPUT_PULLUP);
  pinMode(pinK, INPUT_PULLUP);
  pinMode(rele, OUTPUT);

  dht.begin();
}

// ---------------------- LOOP ----------------------
void loop() {

  // 🔹 Leitura dos botões (NPK)
  bool N = !digitalRead(pinN);
  bool P = !digitalRead(pinP);
  bool K = !digitalRead(pinK);

  // 🔹 Leitura do LDR (simula pH)
  int valorLDR = analogRead(pinLDR);

  // Converter para pH (0 a 14)
  float ph = (valorLDR / 4095.0) * 14.0;

  // 🔹 Leitura do DHT22
  float umidade = dht.readHumidity();

  // 🔹 Tratamento de erro do DHT
  if (isnan(umidade)) {
    Serial.println("⚠️ Erro ao ler DHT22!");
    delay(2000);
    return;
  }

  // 🔹 Entrada de chuva via Serial
  if (Serial.available()) {
    char c = Serial.read();
    if (c == '1') previsaoChuva = 1;
    if (c == '0') previsaoChuva = 0;
  }

  // ---------------------- PRINT ----------------------
  Serial.println("------ STATUS ------");

  Serial.print("N: "); Serial.println(N ? "OK" : "FALTA");
  Serial.print("P: "); Serial.println(P ? "OK" : "FALTA");
  Serial.print("K: "); Serial.println(K ? "OK" : "FALTA");

  Serial.print("pH: "); Serial.println(ph, 2);
  Serial.print("Umidade: "); Serial.println(umidade, 2);

  Serial.print("Chuva prevista: ");
  Serial.println(previsaoChuva ? "SIM" : "NAO");

  // ---------------------- LÓGICA ----------------------
  bool irrigar = false;

  if (
    umidade <= 40 &&           // 🔥 corrigido aqui
    ph >= 5.5 && ph <= 7.5 &&
    N && P && K &&
    previsaoChuva == 0
  ) {
    irrigar = true;
  }

  // ---------------------- AÇÃO ----------------------
  if (irrigar) {
    digitalWrite(rele, HIGH);
    Serial.println("💧 IRRIGANDO...");
  } else {
    digitalWrite(rele, LOW);
    Serial.println("🚫 NAO IRRIGAR");
  }

  Serial.println("-------------------\n");

  delay(2000);
}


