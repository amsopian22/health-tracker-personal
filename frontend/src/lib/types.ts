/**
 * TypeScript types for frontend API communication
 */

export interface ReadinessScore {
    overall_score: number;
    sleep_score: number;
    activity_score: number;
    recovery_score: number;
    hrv_score: number | null;
    z_scores: Record<string, number>;
    anomalies_detected: string[];
    computed_at: string;
}

export interface NutritionRecommendation {
    recommendation_type: string;
    title: string;
    description: string;
    priority: number;
    calories_target: number | null;
    macros: Record<string, number> | null;
}

export interface IngestResponse {
    success: boolean;
    message: string;
    readiness: ReadinessScore;
    recommendations: NutritionRecommendation[];
    processing_time_ms: number;
    sensor_data?: SensorDataInput;
}

export interface SensorDataInput {
    heart_rate: number;
    steps: number;
    calories_burned: number;
    sleep_minutes: number;
    hrv_ms?: number | null;
    spo2?: number | null;
    device_id: string;
    timestamp: string;
}

// IndexedDB local storage types
export interface LocalSensorRecord extends SensorDataInput {
    id: string;
    synced: boolean;
    created_at: string;
}
