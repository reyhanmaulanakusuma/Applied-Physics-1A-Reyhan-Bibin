// RANCANGAN, belum diuji pada perangkat. Isi konstanta dari kalibrasi.
// D2: pulsa 0-5V, A0: tegangan 0-5V; ground bersama.
const byte FLOW_PIN = 2, PRESS_PIN = A0;
volatile unsigned long pulses = 0;
unsigned long lastTime = 0;
const float K = 0.0; // pulsa/liter; isi setelah kalibrasi
const float VREF = 5.0; // ukur tegangan referensi aktual
const float V0 = 0.5, VFS = 4.5, PFS = 150.0; // contoh desain, cek datasheet
const bool PRESS_CALIBRATED = false;
void countPulse() { pulses++; }
void setup() {
  Serial.begin(9600);
  pinMode(FLOW_PIN, INPUT_PULLUP); // hanya jika sesuai tipe keluaran sensor
  attachInterrupt(digitalPinToInterrupt(FLOW_PIN), countPulse, RISING);
  lastTime = millis();
  Serial.println("time_ms,pulses,interval_s,adc,voltage_V,Q_Lmin,P_kPa");
}
void loop() {
  unsigned long now = millis();
  if (now-lastTime < 1000) return;
  noInterrupts(); unsigned long count = pulses; pulses = 0; interrupts();
  float dt = (now-lastTime)/1000.0; lastTime = now;
  int adc = analogRead(PRESS_PIN); float voltage = adc*VREF/1023.0;
  Serial.print(now); Serial.print(','); Serial.print(count); Serial.print(',');
  Serial.print(dt,4); Serial.print(','); Serial.print(adc); Serial.print(',');
  Serial.print(voltage,4); Serial.print(',');
  if (K > 0) Serial.print(60.0*count/(K*dt),4); else Serial.print("NA");
  Serial.print(',');
  if (PRESS_CALIBRATED) Serial.println(PFS*(voltage-V0)/(VFS-V0),4); else Serial.println("NA");
}
