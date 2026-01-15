// Script untuk mengecek koneksi dari environment Frontend ke Backend
// Jalankan dengan: node scripts/check-api.js

const API_URL = "http://localhost:8000";

async function checkBackendConnection() {
    console.log(`🔍 Testing connection to Backend at ${API_URL}...`);

    try {
        // 1. Cek Root Endpoint (Health Check)
        const res = await fetch(`${API_URL}/`);
        console.log(`✅ Backend Root: Status ${res.status} ${res.statusText}`);

        // 2. Cek Endpoint Sensor (Ingest)
        // Kita menggunakan GET ke endpoint yang biasanya menerima POST.
        // Jika mendapat 405 (Method Not Allowed), itu BAGUS (artinya endpoint ada).
        // Jika mendapat 404, artinya endpoint salah.
        // Jika mendapat Connection Refused, artinya backend mati.
        const sensorRes = await fetch(`${API_URL}/api/v1/sensor/ingest`, {
            method: 'GET',
        });

        const statusMsg = sensorRes.status === 405 ? "✅ Endpoint Exists (405 Expected for GET)" : `⚠️ Status: ${sensorRes.status}`;
        console.log(`📡 Sensor Endpoint: ${statusMsg}`);

    } catch (error) {
        console.error(`❌ Connection Failed: ${error.message}`);
        console.log("👉 Pastikan backend berjalan (uv run start) di port 8000.");
    }
}

checkBackendConnection();