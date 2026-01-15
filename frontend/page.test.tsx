import '@testing-library/jest-dom'
import { render, screen } from '@testing-library/react'
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import Page from './src/app/page'


// 1. Mock Data Structure
// Ini adalah struktur data yang dikirim oleh backend/scripts/simulate_device.py
// Gunakan ini untuk memastikan komponen Anda bisa merender data dengan benar.
const MOCK_SENSOR_DATA = {
    heart_rate: 75,
    steps: 1050,
    calories_burned: 505.5,
    sleep_minutes: 420,
    hrv_ms: 65,
    spo2: 98,
    device_id: "test-device-001",
    timestamp: new Date().toISOString()
}

describe('Home Page', () => {
    it('renders without crashing', () => {
        // Buat instance QueryClient baru untuk setiap test
        const queryClient = new QueryClient({
            defaultOptions: {
                queries: {
                    retry: false, // Matikan retry agar test lebih cepat jika fetch gagal
                },
            },
        })

        render(
            <QueryClientProvider client={queryClient}>
                <Page />
            </QueryClientProvider>
        )
    })

    it('matches the simulator data structure', () => {
        // Test ini hanya memverifikasi bahwa kita memiliki referensi data yang benar
        // untuk digunakan saat membangun komponen UI nanti.
        expect(MOCK_SENSOR_DATA).toHaveProperty('heart_rate')
        expect(MOCK_SENSOR_DATA).toHaveProperty('steps')
        expect(typeof MOCK_SENSOR_DATA.heart_rate).toBe('number')
    })
})