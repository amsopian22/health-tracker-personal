import React from 'react';
import { ReadinessScore } from '@/lib/types';

interface OverallScoreProps {
    readiness?: ReadinessScore;
}

export function OverallScore({ readiness }: OverallScoreProps) {
    const score = readiness?.overall_score ? Math.round(readiness.overall_score) : '--';
    const recovery = readiness?.recovery_score ? Math.round(readiness.recovery_score) : 0;

    return (
        <div className="lg:col-span-1 bg-gradient-to-br from-health-600 to-health-800 rounded-3xl p-8 text-white flex flex-col justify-between relative overflow-hidden shadow-lg">
            <div className="absolute top-0 right-0 -mt-4 -mr-4 w-32 h-32 bg-white opacity-10 rounded-full blur-2xl"></div>

            <div>
                <h2 className="text-health-100 font-medium mb-1">Readiness Score</h2>
                <div className="text-7xl font-bold tracking-tighter">{score}</div>
            </div>

            <div className="mt-8 space-y-2">
                <div className="flex justify-between text-sm opacity-80">
                    <span>Recovery</span>
                    <span>{recovery}%</span>
                </div>
                <div className="w-full bg-health-900/30 rounded-full h-2">
                    <div
                        className="bg-white/90 h-2 rounded-full transition-all duration-500"
                        style={{ width: `${recovery}%` }}
                    ></div>
                </div>
            </div>
        </div>
    );
}
