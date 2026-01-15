# Panduan Integrasi Data Real-time (IoT & Wearables)

Dokumen ini menjelaskan cara mengirimkan data kesehatan nyata dari perangkat IoT (ESP32, Arduino) atau Wearables (via Webhook) ke **Hyper-Personalized Health Orchestrator**.

## 1. REST API Endpoint

Cara termudah untuk mengirim data adalah menggunakan HTTP POST Request ke endpoint ingestion.

- **URL**: `http://<SERVER_IP>:8000/api/v1/sensor/ingest`
- **Method**: `POST`
- **Content-Type**: `application/json`

### Format Data (JSON)

Perangkat Anda harus mengirimkan payload JSON berikut:

```json
{
  "device_id": "redmi 14",       // Wajib: ID Unik Perangkat
  "heart_rate": 75,              // Wajib: Heart Rate (BPM)
  "steps": 1250,                 // Wajib: Langkah kumulatif
  "calories_burned": 350.5,      // Wajib: Kalori terbakar (kcal)
  "sleep_minutes": 480,          // Opsional: Durasi tidur (menit)
  "hrv_ms": 45.2,                // Opsional: Heart Rate Variability (ms)
  "spo2": 98.5,                  // Opsional: Saturasi Oksigen (%)
  "timestamp": "2024-01-15T10:00:00Z" // Opsional: ISO 8601 Timestamp (default: waktu server)
}
```

---

## 2. Contoh Kode ESP32 (Arduino)

Berikut adalah contoh kode `.ino` untuk mikrokontroler **ESP32** agar bisa mengirim data sensor detak jantung (misal MAX30102) secara real-time.

**Prasyarat:**
- Library `WiFi.h`
- Library `HTTPClient.h`
- Library `ArduinoJson` (Install via Library Manager)

### Kode Sketch

```cpp
#include <WiFi.h>
#include <HTTPClient.h>
#include <ArduinoJson.h>

// Konfigurasi WiFi
const char* ssid = "NAMA_WIFI_ANDA";
const char* password = "PASSWORD_WIFI";

// Konfigurasi Server (Ganti dengan IP Laptop/Server Anda)
// PENTING: Jangan pakai localhost, pakai IP LAN (misal 192.168.1.5)
const char* serverUrl = "http://192.168.1.5:8000/api/v1/sensor/ingest";
const char* deviceId = "esp32-sensor-01";

void setup() {
  Serial.begin(115200);

  // Koneksi WiFi
  WiFi.begin(ssid, password);
  while (WiFi.status() != WL_CONNECTED) {
    delay(1000);
    Serial.println("Menghubungkan ke WiFi...");
  }
  Serial.println("Terhubung ke WiFi!");
}

void loop() {
  // 1. Baca Sensor (Contoh Dummy Data)
  int heartRate = random(60, 100);
  int steps = millis() / 1000; // Contoh langkah bertambah tiap detik
  float calories = steps * 0.04;

  // 2. Kirim Data jika WiFi Connect
  if (WiFi.status() == WL_CONNECTED) {
    HTTPClient http;
    http.begin(serverUrl);
    http.addHeader("Content-Type", "application/json");

    // Buat JSON Payload
    StaticJsonDocument<200> doc;
    doc["device_id"] = deviceId;
    doc["heart_rate"] = heartRate;
    doc["steps"] = steps;
    doc["calories_burned"] = calories;
    // doc["spo2"] = 98; // Opsional

    String requestBody;
    serializeJson(doc, requestBody);

    // Kirim POST Request
    int httpResponseCode = http.POST(requestBody);

    if (httpResponseCode > 0) {
      String response = http.getString();
      Serial.println("Sukses mengirim data:");
      Serial.println(response);
    } else {
      Serial.print("Error sending POST: ");
      Serial.println(httpResponseCode);
    }

    http.end();
  }

  // Kirim data setiap 5 detik
  delay(5000);
}
```

---

## 3. Integrasi Wearables (Fitbit/Garmin)

Untuk perangkat komersial yang tidak bisa diprogram langsung (seperti Fitbit), Anda perlu menggunakan perantara (Cloud-to-Cloud Integration).

### Pola Integrasi:
1.  **Fitbit API**: Daftar sebagai Developer di [dev.fitbit.com](https://dev.fitbit.com/).
2.  **Webhook**: Buat endpoint di backend Anda (misal `POST /api/v1/webhooks/fitbit`) untuk menerima notifikasi dari Fitbit saat ada data baru.
3.  **Worker**: Saat webhook diterima, download data JSON dari Fitbit, konversi formatnya agar sesuai dengan `SensorDataInput`, lalu simpan ke database.

**Contoh Format Mapping:**
*   Fitbit `activities-heart` -> Backend `heart_rate`
*   Fitbit `activities-steps` -> Backend `steps`

---

## 4. Troubleshooting Koneksi

1.  **Connection Refused**: Pastikan IP server benar. Jika jalan di laptop, gunakan `ipconfig` (Windows) atau `ifconfig` (Mac/Linux) untuk melihat IP LAN (biasanya `192.168.x.x`).
2.  **CORS Error**: Hanya terjadi di browser. Untuk IoT Device (ESP32/Python), CORS tidak berpengaruh.
3.  **Authentication**: Saat ini endpoint `/ingest` terbuka (public) untuk kemudahan IoT. Untuk production, tambahkan header `X-API-Key` di backend dan device.
