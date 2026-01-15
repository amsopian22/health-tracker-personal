import React from 'react';

interface MetricCardProps {
    title: string;
    value: string | number;
    unit: string;
    icon: string;
    trend?: string;
}

export function MetricCard({ title, value, unit, icon, trend }: MetricCardProps) {
    return (
        <div className="bg-white p-5 rounded-2xl border border-gray-100 shadow-sm flex flex-col justify-between hover:shadow-md transition-shadow">
            <div className="flex justify-between items-start">
                <span className="text-2xl">{icon}</span>
                {trend && (
                    <span
                        className={`text-[10px] font-bold px-1.5 py-0.5 rounded ${trend === 'High' ? 'bg-red-100 text-red-600' : 'bg-gray-100 text-gray-600'
                            }`}
                    >
                        {trend}
                    </span>
                )}
            </div>
            <div className="mt-4">
                <p className="text-xs font-medium text-gray-500 uppercase">{title}</p>
                <div className="flex items-baseline space-x-1">
                    <span className="text-2xl font-bold text-gray-900">{value}</span>
                    <span className="text-xs text-gray-400">{unit}</span>
                </div>
            </div>
        </div>
    );
}
