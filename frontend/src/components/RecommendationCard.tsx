'use client';

import type { NutritionRecommendation } from '@/lib/types';

interface RecommendationCardProps {
    recommendation: NutritionRecommendation;
}

export function RecommendationCard({ recommendation }: RecommendationCardProps) {
    const getPriorityBadge = (priority: number) => {
        switch (priority) {
            case 1:
                return { text: 'Critical', class: 'bg-red-500/20 text-red-300' };
            case 2:
                return { text: 'Important', class: 'bg-yellow-500/20 text-yellow-300' };
            case 3:
                return { text: 'Suggested', class: 'bg-blue-500/20 text-blue-300' };
            default:
                return { text: 'Tip', class: 'bg-white/10 text-white/60' };
        }
    };

    const badge = getPriorityBadge(recommendation.priority);

    return (
        <div className="glass-card p-4 hover-lift">
            <div className="flex items-start justify-between gap-3">
                <div className="flex-1">
                    <div className="flex items-center gap-2 mb-1">
                        <h3 className="font-medium text-white">{recommendation.title}</h3>
                        <span className={`text-xs px-2 py-0.5 rounded-full ${badge.class}`}>
                            {badge.text}
                        </span>
                    </div>
                    <p className="text-sm text-white/60 leading-relaxed">
                        {recommendation.description}
                    </p>

                    {/* Macros display if available */}
                    {recommendation.macros && (
                        <div className="flex gap-4 mt-3">
                            {Object.entries(recommendation.macros).map(([key, value]) => (
                                <div key={key} className="text-center">
                                    <span className="text-xs text-white/40 uppercase">{key}</span>
                                    <p className="text-sm font-medium text-health-400">
                                        {Math.round((value as number) * 100)}%
                                    </p>
                                </div>
                            ))}
                        </div>
                    )}

                    {/* Calories target if available */}
                    {recommendation.calories_target && (
                        <div className="mt-3 inline-block px-3 py-1 bg-health-500/20 rounded-lg">
                            <span className="text-sm text-health-300">
                                🔥 Target: {recommendation.calories_target} kcal
                            </span>
                        </div>
                    )}
                </div>
            </div>
        </div>
    );
}
