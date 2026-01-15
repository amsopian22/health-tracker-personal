/**
 * API client for backend communication
 */
import type { IngestResponse, SensorDataInput } from './types';

const API_BASE = process.env.NEXT_PUBLIC_API_URL || '';

/**
 * Fetch latest readiness score for a device
 */
export async function fetchLatestReadiness(
    deviceId: string
): Promise<IngestResponse | null> {
    if (!deviceId) return null;

    // Allow fetching for any device, defaulting to mock only if explicitly 'demo' or on failure
    // if (deviceId === 'demo') {
    //   return getMockReadiness();
    // }

    try {
        const res = await fetch(`${API_BASE}/api/v1/sensor/latest/${deviceId}`);
        if (!res.ok) {
            // If 404, it might just mean no data yet, so return null
            if (res.status === 404) return null;
            throw new Error('Failed to fetch');
        }
        return await res.json();
    } catch (error) {
        console.error('API Error:', error);
        return getMockReadiness();
    }
}

/**
 * Submit new sensor data and get ML inference
 */
export async function submitSensorData(
    data: SensorDataInput
): Promise<IngestResponse> {
    const res = await fetch(`${API_BASE}/api/v1/sensor/ingest`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(data),
    });

    if (!res.ok) {
        throw new Error(`API Error: ${res.status}`);
    }

    return res.json();
}

/**
 * Batch sync local data to backend
 */
export async function batchSync(
    readings: SensorDataInput[]
): Promise<{ processed: number; errors: string[] }> {
    const res = await fetch(`${API_BASE}/api/v1/sensor/batch`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ readings }),
    });

    if (!res.ok) {
        throw new Error(`Sync Error: ${res.status}`);
    }

    return res.json();
}

/**
 * Mock data for demo mode
 */
function getMockReadiness(): IngestResponse {
    return {
        success: true,
        message: 'Demo mode',
        readiness: {
            overall_score: 72,
            sleep_score: 68,
            activity_score: 75,
            recovery_score: 78,
            hrv_score: 65,
            z_scores: { sleep: 0.5, activity: 1.2, heart_rate: -0.3 },
            anomalies_detected: [],
            computed_at: new Date().toISOString(),
        },
        recommendations: [
            {
                recommendation_type: 'performance',
                title: '💪 High Activity Fuel',
                description:
                    "Great activity level! Increase protein intake to 1.6g/kg body weight. Focus on complex carbs for sustained energy.",
                priority: 2,
                calories_target: 2400,
                macros: { protein: 0.35, carbs: 0.45, fat: 0.2 },
            },
            {
                recommendation_type: 'sleep_support',
                title: '😴 Sleep Recovery Foods',
                description:
                    'Include magnesium-rich foods (spinach, almonds) and tryptophan sources (turkey, eggs) to support sleep quality.',
                priority: 3,
                calories_target: null,
                macros: { protein: 0.3, carbs: 0.45, fat: 0.25 },
            },
            {
                recommendation_type: 'hydration',
                title: '💧 Hydration Reminder',
                description:
                    "Aim for 2-3 liters of water today. Add electrolytes if you're exercising or in warm conditions.",
                priority: 4,
                calories_target: null,
                macros: null,
            },
        ],
        processing_time_ms: 15.2,
    };
}
