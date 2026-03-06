import { useState, useEffect, useCallback } from 'react'
import {
    Mail, Instagram, MessageCircle, Volume2, VolumeX,
    Check, Send, Sparkles, Copy, RefreshCw, User,
} from 'lucide-react'
import TerminalLog from './TerminalLog'

const CHANNEL_TABS = [
    { id: 'email', label: 'Email', icon: Mail, color: '#06b6d4' },
    { id: 'instagram', label: 'Instagram', icon: Instagram, color: '#f43f5e' },
    { id: 'whatsapp', label: 'WhatsApp', icon: MessageCircle, color: '#10b981' },
]

export default function CreativeSandbox({ data }) {
    const [campaign, setCampaign] = useState(null)
    const [activeChannel, setActiveChannel] = useState('email')
    const [approving, setApproving] = useState(false)
    const [approved, setApproved] = useState(false)
    const [sendLogs, setSendLogs] = useState([])
    const [showTerminal, setShowTerminal] = useState(false)
    const [speaking, setSpeaking] = useState(false)
    const [selectedCustomerId, setSelectedCustomerId] = useState(null)
    const [generating, setGenerating] = useState(false)

    // Listen for campaign events from AtRiskFeed
    useEffect(() => {
        const handler = (e) => {
            setCampaign(e.detail)
            setApproved(false)
            setShowTerminal(false)
            setSendLogs([])
        }
        window.addEventListener('openCampaign', handler)

        // Check localStorage fallback
        const pending = localStorage.getItem('pendingCampaign')
        if (pending && !campaign) {
            try {
                setCampaign(JSON.parse(pending))
                localStorage.removeItem('pendingCampaign')
            } catch { }
        }

        return () => window.removeEventListener('openCampaign', handler)
    }, [])

    const generateForCustomer = async (customerId) => {
        setGenerating(true)
        setApproved(false)
        setShowTerminal(false)
        setSendLogs([])

        try {
            const res = await fetch('/api/campaigns/generate', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ customer_id: customerId }),
            })
            const data = await res.json()
            setCampaign(data)
            setSelectedCustomerId(customerId)
        } catch (err) {
            console.error('Failed to generate campaign:', err)
        } finally {
            setGenerating(false)
        }
    }

    const handleApprove = async () => {
        if (!campaign) return
        setApproving(true)

        try {
            const res = await fetch('/api/campaigns/approve', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    customer_id: campaign.customer_id,
                    campaign: campaign,
                }),
            })
            const result = await res.json()
            setSendLogs(result.logs || [])
            setShowTerminal(true)
            setApproved(true)
        } catch (err) {
            console.error('Campaign approval failed:', err)
        } finally {
            setApproving(false)
        }
    }

    const handleVoicePreview = () => {
        if (!campaign) return

        if (speaking) {
            window.speechSynthesis.cancel()
            setSpeaking(false)
            return
        }

        const channel = campaign.channels[activeChannel]
        const text = channel.body || channel.caption || channel.message || ''

        // Clean markdown formatting
        const cleanText = text
            .replace(/\*\*/g, '')
            .replace(/[🎯🎟️💰📧📸💬🚀✨🤝🛡️💎📦📱✅🎁🏆🔥💜🥺👋💪🎉]/g, '')
            .replace(/\[link\]/g, '')
            .trim()

        const utterance = new SpeechSynthesisUtterance(cleanText)
        utterance.rate = 0.9
        utterance.pitch = 1.0
        utterance.onend = () => setSpeaking(false)
        utterance.onerror = () => setSpeaking(false)

        setSpeaking(true)
        window.speechSynthesis.speak(utterance)
    }

    const copyToClipboard = (text) => {
        navigator.clipboard.writeText(text).catch(console.error)
    }

    // Get all at-risk customers for quick selection
    const atRiskCustomers = [
        ...(data.segments.whales || []).filter(c => c.flagged),
        ...(data.segments.at_risk || []),
    ].sort((a, b) => b.clv - a.clv)

    const renderChannelContent = () => {
        if (!campaign) return null
        const channel = campaign.channels[activeChannel]

        if (activeChannel === 'email') {
            return (
                <div className="space-y-4">
                    <div className="p-3 rounded-lg" style={{ background: 'rgba(6,182,212,0.08)' }}>
                        <p className="text-xs text-text-muted mb-1">Subject Line</p>
                        <p className="text-sm font-semibold text-text-primary">{channel.subject}</p>
                    </div>
                    <div className="p-4 rounded-lg bg-white/[0.02] border border-white/5">
                        <pre className="text-sm text-text-secondary whitespace-pre-wrap font-sans leading-relaxed">
                            {channel.body}
                        </pre>
                    </div>
                    <div className="flex items-center gap-3 text-xs text-text-muted">
                        <span className="px-2 py-1 rounded-md bg-accent-cyan/10 text-accent-cyan font-medium">
                            Coupon: {channel.coupon_code}
                        </span>
                        <span className="px-2 py-1 rounded-md bg-accent-emerald/10 text-accent-emerald font-medium">
                            Discount: {channel.discount}
                        </span>
                    </div>
                </div>
            )
        }

        if (activeChannel === 'instagram') {
            return (
                <div className="space-y-4">
                    <div className="p-4 rounded-lg bg-white/[0.02] border border-white/5">
                        <pre className="text-sm text-text-secondary whitespace-pre-wrap font-sans leading-relaxed">
                            {channel.caption}
                        </pre>
                    </div>
                    <div className="grid grid-cols-2 gap-3">
                        <div className="p-3 rounded-lg" style={{ background: 'rgba(244,63,94,0.08)' }}>
                            <p className="text-xs text-text-muted mb-1">Suggested Visual</p>
                            <p className="text-xs text-text-secondary">{channel.suggested_visual}</p>
                        </div>
                        <div className="p-3 rounded-lg" style={{ background: 'rgba(244,63,94,0.08)' }}>
                            <p className="text-xs text-text-muted mb-1">Best Post Time</p>
                            <p className="text-xs text-text-secondary">{channel.best_posting_time}</p>
                        </div>
                    </div>
                </div>
            )
        }

        if (activeChannel === 'whatsapp') {
            return (
                <div className="space-y-4">
                    {/* WhatsApp-like message bubble */}
                    <div className="max-w-md">
                        <div className="p-4 rounded-2xl rounded-tl-sm" style={{ background: '#005c4b' }}>
                            <pre className="text-sm text-white whitespace-pre-wrap font-sans leading-relaxed">
                                {channel.message}
                            </pre>
                            <p className="text-right text-xs text-green-300 mt-2 opacity-70">
                                {new Date().toLocaleTimeString('en-IN', { hour: '2-digit', minute: '2-digit' })} ✓✓
                            </p>
                        </div>
                    </div>
                </div>
            )
        }
    }

    return (
        <div className="space-y-6 animate-fade-in-up">
            {/* Header */}
            <div className="flex items-center justify-between">
                <div>
                    <h2 className="text-2xl font-bold text-text-primary flex items-center gap-3">
                        <Sparkles className="w-6 h-6 text-accent-secondary" />
                        Creative Sandbox
                    </h2>
                    <p className="text-text-muted text-sm mt-1">
                        GenAI-powered hyper-personalized recovery campaigns
                    </p>
                </div>
            </div>

            {/* Customer Quick Select */}
            <div className="glass-card p-5">
                <h3 className="text-sm font-semibold text-text-secondary mb-3 flex items-center gap-2">
                    <User className="w-4 h-4" />
                    Select a customer to generate a campaign
                </h3>
                <div className="flex flex-wrap gap-2">
                    {atRiskCustomers.slice(0, 8).map((c) => (
                        <button
                            key={c.id}
                            onClick={() => generateForCustomer(c.id)}
                            disabled={generating}
                            className={`px-3 py-2 rounded-lg text-xs font-medium transition-all border ${campaign?.customer_id === c.id
                                    ? 'border-accent-primary bg-accent-primary/15 text-text-primary'
                                    : 'border-white/8 bg-white/[0.02] text-text-secondary hover:bg-white/5'
                                }`}
                        >
                            {c.name.split(' ')[0]} — ₹{(c.clv / 1000).toFixed(0)}k
                        </button>
                    ))}
                </div>
            </div>

            {/* Campaign Preview */}
            {campaign ? (
                <div className="glass-card p-6">
                    {/* Campaign Header */}
                    <div className="flex items-center justify-between mb-5">
                        <div>
                            <h3 className="text-base font-semibold text-text-primary">
                                Campaign for {campaign.customer_name}
                            </h3>
                            <div className="flex items-center gap-3 mt-1">
                                <span className="text-xs text-text-muted">Segment: {campaign.segment}</span>
                                <span className="text-xs px-2 py-0.5 rounded-full bg-accent-primary/15 text-accent-primary font-medium">
                                    {campaign.coupon_code}
                                </span>
                                {campaign.pain_points_addressed?.length > 0 && (
                                    <span className="text-xs text-accent-rose">
                                        Addressing: {campaign.pain_points_addressed.join(', ')}
                                    </span>
                                )}
                            </div>
                        </div>
                        <div className="flex items-center gap-2">
                            <button onClick={handleVoicePreview} className="btn-ghost flex items-center gap-2 text-xs">
                                {speaking ? <VolumeX className="w-4 h-4" /> : <Volume2 className="w-4 h-4" />}
                                {speaking ? 'Stop' : 'Voice Preview'}
                            </button>
                            <button
                                onClick={() => {
                                    const channel = campaign.channels[activeChannel]
                                    copyToClipboard(channel.body || channel.caption || channel.message || '')
                                }}
                                className="btn-ghost flex items-center gap-2 text-xs"
                            >
                                <Copy className="w-4 h-4" /> Copy
                            </button>
                        </div>
                    </div>

                    {/* Channel Tabs */}
                    <div className="flex gap-1 mb-5 p-1 glass-card-static rounded-xl inline-flex">
                        {CHANNEL_TABS.map((tab) => {
                            const Icon = tab.icon
                            const isActive = activeChannel === tab.id
                            return (
                                <button
                                    key={tab.id}
                                    onClick={() => setActiveChannel(tab.id)}
                                    className={`flex items-center gap-2 px-4 py-2 rounded-lg text-xs font-medium transition-all ${isActive ? 'bg-white/10 text-text-primary' : 'text-text-muted hover:text-text-secondary'
                                        }`}
                                >
                                    <Icon className="w-3.5 h-3.5" style={{ color: isActive ? tab.color : undefined }} />
                                    {tab.label}
                                </button>
                            )
                        })}
                    </div>

                    {/* Content */}
                    {renderChannelContent()}

                    {/* Action Buttons */}
                    <div className="flex items-center gap-3 mt-6 pt-5 border-t border-white/5">
                        {!approved ? (
                            <button
                                onClick={handleApprove}
                                disabled={approving}
                                className="btn-success flex items-center gap-2"
                            >
                                {approving ? (
                                    <>
                                        <RefreshCw className="w-4 h-4 animate-spin" />
                                        Deploying Campaign...
                                    </>
                                ) : (
                                    <>
                                        <Send className="w-4 h-4" />
                                        Approve & Send Campaign
                                    </>
                                )}
                            </button>
                        ) : (
                            <div className="flex items-center gap-2 px-4 py-2 rounded-xl" style={{ background: 'rgba(16,185,129,0.15)' }}>
                                <Check className="w-4 h-4 text-accent-emerald" />
                                <span className="text-sm font-medium text-accent-emerald">Campaign Sent Successfully!</span>
                            </div>
                        )}
                        <button
                            onClick={() => generateForCustomer(campaign.customer_id)}
                            className="btn-ghost flex items-center gap-2"
                        >
                            <RefreshCw className="w-4 h-4" />
                            Regenerate
                        </button>
                    </div>
                </div>
            ) : (
                <div className="glass-card p-12 text-center">
                    <Sparkles className="w-12 h-12 text-accent-secondary mx-auto mb-4 opacity-40" />
                    <p className="text-text-muted">Select a customer above or click "Fix" in the At-Risk Feed to generate a campaign</p>
                </div>
            )}

            {/* Terminal Log */}
            {showTerminal && sendLogs.length > 0 && (
                <div className="animate-fade-in-up">
                    <TerminalLog logs={sendLogs} title="Campaign Deployment — Simulated SMTP / API" autoAnimate={true} />
                </div>
            )}
        </div>
    )
}
