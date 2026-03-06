import { useState, useCallback } from 'react'
import {
    AlertTriangle, Shield, Zap, TrendingDown,
    Clock, Mail, Star, ChevronDown, ChevronUp, Eye,
} from 'lucide-react'

export default function AtRiskFeed({ data }) {
    const [atRiskCustomers, setAtRiskCustomers] = useState(null)
    const [loading, setLoading] = useState(false)
    const [expandedId, setExpandedId] = useState(null)
    const [selectedCustomer, setSelectedCustomer] = useState(null)
    const [generatingCampaign, setGeneratingCampaign] = useState(false)

    // Get at-risk feed from combined data
    const getFeedCustomers = useCallback(() => {
        const atRisk = data.segments.at_risk || []
        const flaggedWhales = (data.segments.whales || []).filter(c => c.flagged)
        const combined = [...flaggedWhales, ...atRisk].sort((a, b) => b.clv - a.clv)
        return combined
    }, [data])

    const customers = atRiskCustomers || getFeedCustomers()
    const painPoints = data.sentiment?.pain_points || []

    const handleFix = async (customer) => {
        setSelectedCustomer(customer)
        setGeneratingCampaign(true)

        try {
            const res = await fetch('/api/campaigns/generate', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ customer_id: customer.id }),
            })
            const campaign = await res.json()

            // Dispatch custom event to switch to Creative Sandbox with this campaign
            window.dispatchEvent(new CustomEvent('openCampaign', { detail: campaign }))
            // Also store in localStorage as fallback
            localStorage.setItem('pendingCampaign', JSON.stringify(campaign))
        } catch (err) {
            console.error('Campaign generation failed:', err)
        } finally {
            setGeneratingCampaign(false)
        }
    }

    const getPriorityBadge = (customer) => {
        if (customer.segment === 'whale' && customer.flagged) {
            return (
                <span className="px-2.5 py-1 rounded-full text-xs font-bold" style={{ background: 'rgba(244,63,94,0.2)', color: '#f43f5e' }}>
                    🔴 IMMEDIATE
                </span>
            )
        }
        if (customer.flagged) {
            return (
                <span className="px-2.5 py-1 rounded-full text-xs font-bold" style={{ background: 'rgba(245,158,11,0.2)', color: '#f59e0b' }}>
                    🟡 HIGH
                </span>
            )
        }
        return (
            <span className="px-2.5 py-1 rounded-full text-xs font-bold" style={{ background: 'rgba(99,102,241,0.2)', color: '#6366f1' }}>
                🟠 MEDIUM
            </span>
        )
    }

    return (
        <div className="space-y-6 animate-fade-in-up">
            {/* Header */}
            <div className="flex items-center justify-between">
                <div>
                    <h2 className="text-2xl font-bold text-text-primary flex items-center gap-3">
                        <AlertTriangle className="w-6 h-6 text-accent-rose" />
                        At-Risk Feed
                    </h2>
                    <p className="text-text-muted text-sm mt-1">
                        {customers.length} customers need attention • Sorted by CLV (highest value first)
                    </p>
                </div>
                <div className="flex items-center gap-2 px-3 py-1.5 glass-card-static rounded-full">
                    <Shield className="w-4 h-4 text-accent-rose" />
                    <span className="text-xs text-text-secondary font-medium">{customers.filter(c => c.flagged).length} Flagged</span>
                </div>
            </div>

            {/* Pain Points Summary */}
            {painPoints.length > 0 && (
                <div className="glass-card p-5">
                    <h3 className="text-sm font-semibold text-text-secondary mb-3 flex items-center gap-2">
                        <TrendingDown className="w-4 h-4 text-accent-rose" />
                        Top Pain Points Across All Customers
                    </h3>
                    <div className="flex flex-wrap gap-2">
                        {painPoints.map((pp, i) => (
                            <span
                                key={i}
                                className="px-3 py-1.5 rounded-lg text-xs font-medium border"
                                style={{
                                    background: 'rgba(244,63,94,0.08)',
                                    borderColor: 'rgba(244,63,94,0.2)',
                                    color: '#fda4af',
                                }}
                            >
                                {pp.issue} <span className="opacity-60">×{pp.frequency}</span>
                            </span>
                        ))}
                    </div>
                </div>
            )}

            {/* Customer Cards */}
            <div className="space-y-3">
                {customers.map((customer, i) => {
                    const isExpanded = expandedId === customer.id
                    return (
                        <div
                            key={customer.id}
                            className={`glass-card p-5 transition-all duration-300 ${customer.flagged ? 'border-accent-rose/30' : ''}`}
                            style={{ animationDelay: `${i * 80}ms` }}
                        >
                            {/* Main Row */}
                            <div className="flex items-center justify-between">
                                <div className="flex items-center gap-4 flex-1">
                                    {/* Avatar */}
                                    <div
                                        className="w-12 h-12 rounded-xl flex items-center justify-center text-lg font-bold text-white shrink-0"
                                        style={{
                                            background: customer.segment === 'whale'
                                                ? 'linear-gradient(135deg, #6366f1, #8b5cf6)'
                                                : 'linear-gradient(135deg, #f43f5e, #e11d48)'
                                        }}
                                    >
                                        {customer.name.charAt(0)}
                                    </div>

                                    {/* Info */}
                                    <div className="min-w-0">
                                        <div className="flex items-center gap-2 flex-wrap">
                                            <h4 className="text-sm font-semibold text-text-primary">{customer.name}</h4>
                                            {getPriorityBadge(customer)}
                                            {customer.segment === 'whale' && (
                                                <span className="px-2 py-0.5 rounded-full text-xs" style={{ background: 'rgba(99,102,241,0.15)', color: '#818cf8' }}>
                                                    🐋 Whale
                                                </span>
                                            )}
                                        </div>
                                        <div className="flex items-center gap-4 mt-1 text-xs text-text-muted">
                                            <span className="flex items-center gap-1">
                                                <Mail className="w-3 h-3" /> {customer.email}
                                            </span>
                                            <span className="flex items-center gap-1">
                                                <Clock className="w-3 h-3" /> Last seen {customer.days_since_last_purchase}d ago
                                            </span>
                                        </div>
                                    </div>
                                </div>

                                {/* Right Side */}
                                <div className="flex items-center gap-3 shrink-0">
                                    <div className="text-right">
                                        <p className="text-sm font-bold text-text-primary">₹{customer.clv.toLocaleString('en-IN')}</p>
                                        <p className="text-xs text-text-muted">CLV</p>
                                    </div>

                                    <button
                                        onClick={() => handleFix(customer)}
                                        disabled={generatingCampaign && selectedCustomer?.id === customer.id}
                                        className="btn-danger flex items-center gap-2 text-xs px-4 py-2"
                                    >
                                        {generatingCampaign && selectedCustomer?.id === customer.id ? (
                                            <>
                                                <Zap className="w-3.5 h-3.5 animate-spin" />
                                                Generating...
                                            </>
                                        ) : (
                                            <>
                                                <Zap className="w-3.5 h-3.5" />
                                                Fix
                                            </>
                                        )}
                                    </button>

                                    <button
                                        onClick={() => setExpandedId(isExpanded ? null : customer.id)}
                                        className="p-2 rounded-lg hover:bg-white/5 transition-colors"
                                    >
                                        {isExpanded ? <ChevronUp className="w-4 h-4 text-text-muted" /> : <ChevronDown className="w-4 h-4 text-text-muted" />}
                                    </button>
                                </div>
                            </div>

                            {/* Expanded Details */}
                            {isExpanded && (
                                <div className="mt-4 pt-4 border-t border-white/5 grid grid-cols-2 md:grid-cols-4 gap-4 animate-fade-in-up">
                                    <div>
                                        <p className="text-xs text-text-muted">Total Spent</p>
                                        <p className="text-sm font-semibold text-text-primary">₹{customer.total_spent.toLocaleString('en-IN')}</p>
                                    </div>
                                    <div>
                                        <p className="text-xs text-text-muted">Orders</p>
                                        <p className="text-sm font-semibold text-text-primary">{customer.total_orders}</p>
                                    </div>
                                    <div>
                                        <p className="text-xs text-text-muted">Avg Order</p>
                                        <p className="text-sm font-semibold text-text-primary">₹{customer.avg_order_value.toLocaleString('en-IN')}</p>
                                    </div>
                                    <div>
                                        <p className="text-xs text-text-muted">Freq / Year</p>
                                        <p className="text-sm font-semibold text-text-primary">{customer.purchase_frequency_per_year}</p>
                                    </div>
                                    {customer.pain_points?.length > 0 && (
                                        <div className="col-span-full">
                                            <p className="text-xs text-text-muted mb-2">Pain Points:</p>
                                            <div className="flex flex-wrap gap-2">
                                                {customer.pain_points.map((pp, j) => (
                                                    <span key={j} className="px-2 py-1 rounded-md text-xs" style={{ background: 'rgba(244,63,94,0.15)', color: '#fda4af' }}>
                                                        {pp}
                                                    </span>
                                                ))}
                                            </div>
                                        </div>
                                    )}
                                </div>
                            )}
                        </div>
                    )
                })}
            </div>
        </div>
    )
}
