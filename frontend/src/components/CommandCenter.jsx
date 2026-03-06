import { useState, useEffect } from 'react'
import {
    BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Legend,
    PieChart, Pie, Cell, AreaChart, Area,
} from 'recharts'
import {
    TrendingUp, Users, AlertTriangle, Crown, DollarSign,
    Target, ArrowUpRight, ArrowDownRight,
} from 'lucide-react'
import WhatIfSlider from './WhatIfSlider'

const COLORS = {
    indigo: '#6366f1',
    emerald: '#10b981',
    rose: '#f43f5e',
    amber: '#f59e0b',
    cyan: '#06b6d4',
    violet: '#8b5cf6',
}

const PIE_COLORS = [COLORS.indigo, COLORS.rose, COLORS.amber]

const CustomTooltip = ({ active, payload, label }) => {
    if (!active || !payload?.length) return null
    return (
        <div className="glass-card-static p-3 text-xs">
            <p className="text-text-primary font-semibold mb-1">{label}</p>
            {payload.map((entry, i) => (
                <p key={i} style={{ color: entry.color }} className="flex items-center gap-1">
                    <span className="w-2 h-2 rounded-full inline-block" style={{ background: entry.color }} />
                    {entry.name}: ₹{Number(entry.value).toLocaleString('en-IN')}
                </p>
            ))}
        </div>
    )
}

export default function CommandCenter({ data }) {
    const { segments, sentiment } = data
    const { summary } = segments

    // Prepare chart data
    const segmentChartData = [
        { name: '🐋 Whales', value: summary.whale_count, color: COLORS.indigo },
        { name: '⚠️ At-Risk', value: summary.at_risk_count, color: COLORS.rose },
        { name: '📊 Low', value: summary.low_potential_count, color: COLORS.amber },
    ]

    // Customer CLV bar chart (top 10)
    const topCustomers = segments.all_customers.slice(0, 10).map(c => ({
        name: c.name.split(' ')[0],
        clv: c.clv,
        spent: c.total_spent,
        segment: c.segment,
    }))

    // Revenue vs CLV comparison
    const comparisonData = [
        { name: 'Current Revenue', value: summary.total_revenue, fill: COLORS.emerald },
        { name: 'Predicted CLV', value: summary.total_clv, fill: COLORS.indigo },
    ]

    const clvGrowth = ((summary.total_clv - summary.total_revenue) / summary.total_revenue * 100).toFixed(1)

    const stats = [
        {
            label: 'Total Predicted CLV',
            value: `₹${(summary.total_clv / 100000).toFixed(1)}L`,
            change: `+${clvGrowth}%`,
            trend: 'up',
            icon: TrendingUp,
            style: 'stat-card-indigo',
            iconColor: COLORS.indigo,
        },
        {
            label: 'Current Revenue',
            value: `₹${(summary.total_revenue / 100000).toFixed(1)}L`,
            change: 'Lifetime',
            trend: 'up',
            icon: DollarSign,
            style: 'stat-card-emerald',
            iconColor: COLORS.emerald,
        },
        {
            label: 'At-Risk Customers',
            value: summary.at_risk_count,
            change: `${((summary.at_risk_count / summary.total_customers) * 100).toFixed(0)}% of total`,
            trend: 'down',
            icon: AlertTriangle,
            style: 'stat-card-rose',
            iconColor: COLORS.rose,
        },
        {
            label: 'Whale Customers',
            value: summary.whale_count,
            change: `${((summary.whale_count / summary.total_customers) * 100).toFixed(0)}% of total`,
            trend: 'up',
            icon: Crown,
            style: 'stat-card-amber',
            iconColor: COLORS.amber,
        },
    ]

    return (
        <div className="space-y-6 animate-fade-in-up">
            {/* Header */}
            <div className="flex items-center justify-between">
                <div>
                    <h2 className="text-2xl font-bold text-text-primary">Command Center</h2>
                    <p className="text-text-muted text-sm mt-1">Real-time CLV intelligence powered by 4 AI agents</p>
                </div>
                <div className="flex items-center gap-2 px-3 py-1.5 glass-card-static rounded-full">
                    <div className="w-2 h-2 rounded-full bg-accent-emerald animate-pulse" />
                    <span className="text-xs text-text-secondary font-medium">Pipeline Active</span>
                </div>
            </div>

            {/* Stats Grid */}
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
                {stats.map((stat, i) => {
                    const Icon = stat.icon
                    return (
                        <div
                            key={stat.label}
                            className={`${stat.style} rounded-2xl p-5 transition-all duration-300 hover:scale-[1.02]`}
                            style={{ animationDelay: `${i * 100}ms` }}
                        >
                            <div className="flex items-start justify-between mb-3">
                                <div className="p-2 rounded-xl" style={{ background: `${stat.iconColor}20` }}>
                                    <Icon className="w-5 h-5" style={{ color: stat.iconColor }} />
                                </div>
                                <span className={`text-xs font-medium flex items-center gap-1 ${stat.trend === 'up' ? 'text-accent-emerald' : 'text-accent-rose'}`}>
                                    {stat.trend === 'up' ? <ArrowUpRight className="w-3 h-3" /> : <ArrowDownRight className="w-3 h-3" />}
                                    {stat.change}
                                </span>
                            </div>
                            <p className="text-2xl font-bold text-text-primary">{stat.value}</p>
                            <p className="text-xs text-text-muted mt-1">{stat.label}</p>
                        </div>
                    )
                })}
            </div>

            {/* Charts Row */}
            <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
                {/* CLV vs Revenue */}
                <div className="glass-card p-6 lg:col-span-2">
                    <h3 className="text-sm font-semibold text-text-secondary mb-4 flex items-center gap-2">
                        <Target className="w-4 h-4 text-accent-primary" />
                        Total Predicted CLV vs. Current Revenue
                    </h3>
                    <ResponsiveContainer width="100%" height={280}>
                        <BarChart data={topCustomers} barGap={4}>
                            <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.05)" />
                            <XAxis dataKey="name" tick={{ fill: '#94a3b8', fontSize: 12 }} axisLine={false} tickLine={false} />
                            <YAxis tick={{ fill: '#94a3b8', fontSize: 12 }} axisLine={false} tickLine={false} tickFormatter={v => `₹${(v / 1000).toFixed(0)}k`} />
                            <Tooltip content={<CustomTooltip />} />
                            <Legend wrapperStyle={{ fontSize: 12, color: '#94a3b8' }} />
                            <Bar dataKey="spent" name="Revenue" fill={COLORS.emerald} radius={[4, 4, 0, 0]} opacity={0.8} />
                            <Bar dataKey="clv" name="Predicted CLV" fill={COLORS.indigo} radius={[4, 4, 0, 0]} opacity={0.8} />
                        </BarChart>
                    </ResponsiveContainer>
                </div>

                {/* Segment Distribution */}
                <div className="glass-card p-6">
                    <h3 className="text-sm font-semibold text-text-secondary mb-4 flex items-center gap-2">
                        <Users className="w-4 h-4 text-accent-secondary" />
                        Segment Distribution
                    </h3>
                    <ResponsiveContainer width="100%" height={200}>
                        <PieChart>
                            <Pie
                                data={segmentChartData}
                                cx="50%"
                                cy="50%"
                                innerRadius={55}
                                outerRadius={80}
                                paddingAngle={5}
                                dataKey="value"
                            >
                                {segmentChartData.map((entry, i) => (
                                    <Cell key={i} fill={PIE_COLORS[i]} />
                                ))}
                            </Pie>
                            <Tooltip />
                        </PieChart>
                    </ResponsiveContainer>
                    <div className="space-y-2 mt-2">
                        {segmentChartData.map((seg, i) => (
                            <div key={seg.name} className="flex items-center justify-between text-xs">
                                <div className="flex items-center gap-2">
                                    <div className="w-3 h-3 rounded-full" style={{ background: PIE_COLORS[i] }} />
                                    <span className="text-text-secondary">{seg.name}</span>
                                </div>
                                <span className="text-text-primary font-semibold">{seg.value}</span>
                            </div>
                        ))}
                    </div>
                </div>
            </div>

            {/* What-If Slider */}
            <WhatIfSlider initialData={segments} />

            {/* Sentiment Overview */}
            <div className="glass-card p-6">
                <h3 className="text-sm font-semibold text-text-secondary mb-4">📊 Sentiment Overview</h3>
                <div className="grid grid-cols-3 gap-4">
                    <div className="text-center p-4 rounded-xl" style={{ background: `${COLORS.emerald}15` }}>
                        <p className="text-2xl font-bold text-accent-emerald">{sentiment.total_positive}</p>
                        <p className="text-xs text-text-muted mt-1">Positive Reviews</p>
                    </div>
                    <div className="text-center p-4 rounded-xl" style={{ background: `${COLORS.rose}15` }}>
                        <p className="text-2xl font-bold text-accent-rose">{sentiment.total_negative}</p>
                        <p className="text-xs text-text-muted mt-1">Negative Reviews</p>
                    </div>
                    <div className="text-center p-4 rounded-xl" style={{ background: `${COLORS.amber}15` }}>
                        <p className="text-2xl font-bold text-accent-amber">{sentiment.total_neutral}</p>
                        <p className="text-xs text-text-muted mt-1">Neutral Reviews</p>
                    </div>
                </div>
                {sentiment.pain_points.length > 0 && (
                    <div className="mt-4">
                        <p className="text-xs text-text-muted mb-2">Top Pain Points:</p>
                        <div className="flex flex-wrap gap-2">
                            {sentiment.pain_points.slice(0, 5).map((pp, i) => (
                                <span key={i} className="px-3 py-1 rounded-full text-xs font-medium" style={{ background: `${COLORS.rose}20`, color: COLORS.rose }}>
                                    {pp.issue} ({pp.frequency})
                                </span>
                            ))}
                        </div>
                    </div>
                )}
            </div>
        </div>
    )
}
