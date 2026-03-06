import { useState, useCallback } from 'react'
import {
    BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer,
} from 'recharts'
import { SlidersHorizontal, TrendingUp } from 'lucide-react'

export default function WhatIfSlider({ initialData }) {
    const [retentionRate, setRetentionRate] = useState(80)
    const [whatIfData, setWhatIfData] = useState(null)
    const [loading, setLoading] = useState(false)

    const fetchWhatIf = useCallback(async (rate) => {
        try {
            setLoading(true)
            const res = await fetch('/api/whatif', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ retention_rate: rate / 100 }),
            })
            const data = await res.json()
            setWhatIfData(data)
        } catch (err) {
            console.error('What-If fetch failed:', err)
        } finally {
            setLoading(false)
        }
    }, [])

    const handleSliderChange = (e) => {
        const val = parseInt(e.target.value)
        setRetentionRate(val)
        fetchWhatIf(val)
    }

    // Use whatIfData if available, or build from initialData
    const chartData = (() => {
        const customers = whatIfData?.customers || initialData?.all_customers || []
        return customers
            .sort((a, b) => b.clv - a.clv)
            .slice(0, 10)
            .map(c => ({
                name: c.name.split(' ')[0],
                clv: Math.round(c.clv),
            }))
    })()

    const totalCLV = whatIfData?.summary?.total_clv || initialData?.summary?.total_clv || 0
    const whaleCount = whatIfData?.summary?.whale_count || initialData?.summary?.whale_count || 0
    const atRiskCount = whatIfData?.summary?.at_risk_count || initialData?.summary?.at_risk_count || 0

    const getRetentionColor = () => {
        if (retentionRate >= 80) return '#10b981'
        if (retentionRate >= 60) return '#f59e0b'
        return '#f43f5e'
    }

    return (
        <div className="glass-card p-6">
            <div className="flex items-center justify-between mb-6">
                <div className="flex items-center gap-3">
                    <div className="p-2 rounded-xl" style={{ background: '#6366f120' }}>
                        <SlidersHorizontal className="w-5 h-5 text-accent-primary" />
                    </div>
                    <div>
                        <h3 className="text-sm font-semibold text-text-primary">What-If Analysis</h3>
                        <p className="text-xs text-text-muted">Adjust retention rate to see CLV projections</p>
                    </div>
                </div>
                <div className="flex items-center gap-2">
                    <span className="text-3xl font-bold" style={{ color: getRetentionColor() }}>
                        {retentionRate}%
                    </span>
                    <span className="text-xs text-text-muted">retention</span>
                </div>
            </div>

            {/* Slider */}
            <div className="mb-6 px-2">
                <input
                    type="range"
                    min="30"
                    max="99"
                    value={retentionRate}
                    onChange={handleSliderChange}
                    className="w-full"
                />
                <div className="flex justify-between text-xs text-text-muted mt-2">
                    <span>30% (High Churn)</span>
                    <span>65% (Average)</span>
                    <span>99% (Excellent)</span>
                </div>
            </div>

            {/* Metrics */}
            <div className="grid grid-cols-3 gap-4 mb-6">
                <div className="text-center p-3 rounded-xl" style={{ background: 'rgba(99,102,241,0.1)' }}>
                    <p className="text-lg font-bold text-accent-primary">₹{(totalCLV / 100000).toFixed(1)}L</p>
                    <p className="text-xs text-text-muted">Projected CLV</p>
                </div>
                <div className="text-center p-3 rounded-xl" style={{ background: 'rgba(16,185,129,0.1)' }}>
                    <p className="text-lg font-bold text-accent-emerald">{whaleCount}</p>
                    <p className="text-xs text-text-muted">Whales</p>
                </div>
                <div className="text-center p-3 rounded-xl" style={{ background: 'rgba(244,63,94,0.1)' }}>
                    <p className="text-lg font-bold text-accent-rose">{atRiskCount}</p>
                    <p className="text-xs text-text-muted">At-Risk</p>
                </div>
            </div>

            {/* Chart */}
            <ResponsiveContainer width="100%" height={220}>
                <BarChart data={chartData} barCategoryGap="20%">
                    <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.05)" />
                    <XAxis dataKey="name" tick={{ fill: '#94a3b8', fontSize: 11 }} axisLine={false} tickLine={false} />
                    <YAxis tick={{ fill: '#94a3b8', fontSize: 11 }} axisLine={false} tickLine={false} tickFormatter={v => `₹${(v / 1000).toFixed(0)}k`} />
                    <Tooltip
                        contentStyle={{ background: 'rgba(17,24,39,0.9)', border: '1px solid rgba(255,255,255,0.1)', borderRadius: 8, fontSize: 12 }}
                        formatter={(v) => [`₹${Number(v).toLocaleString('en-IN')}`, 'CLV']}
                    />
                    <Bar dataKey="clv" fill={getRetentionColor()} radius={[6, 6, 0, 0]} opacity={0.85} />
                </BarChart>
            </ResponsiveContainer>
        </div>
    )
}
