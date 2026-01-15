import React from 'react';
import { NutritionRecommendation } from '@/lib/types';

interface RecommendationListProps {
    recommendations: NutritionRecommendation[];
}

export function RecommendationList({ recommendations }: RecommendationListProps) {
    return (
        <div>
            <h3 className="text-xl font-bold text-gray-800 mb-4">AI Recommendations</h3>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
                {recommendations.map((rec, idx) => (
                    <div
                        key={idx}
                        className="bg-white p-6 rounded-2xl border border-gray-100 shadow-sm hover:shadow-md transition-all"
                    >
                        <div className="flex items-center justify-between mb-3">
                            <span className="text-xs font-bold uppercase tracking-wider text-health-600 bg-health-50 px-2 py-1 rounded">
                                {rec.recommendation_type?.replace('_', ' ')}
                            </span>
                        </div>
                        <h4 className="font-bold text-gray-900 mb-2">{rec.title}</h4>
                        <p className="text-sm text-gray-600 leading-relaxed">
                            {rec.description}
                        </p>
                    </div>
                ))}
                {recommendations.length === 0 && (
                    <div className="col-span-3 text-center py-12 text-gray-400 bg-white rounded-2xl border border-dashed border-gray-200">
                        Waiting for data needed to generate recommendations...
                    </div>
                )}
            </div>
        </div>
    );
}
