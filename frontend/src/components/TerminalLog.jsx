import { useState, useEffect, useRef } from 'react'
import { Terminal, CheckCircle, Loader, Clock } from 'lucide-react'

export default function TerminalLog({ logs = [], title = "Agent Pipeline", autoAnimate = true }) {
    const [visibleLogs, setVisibleLogs] = useState([])
    const containerRef = useRef(null)

    useEffect(() => {
        if (!autoAnimate) {
            setVisibleLogs(logs)
            return
        }

        setVisibleLogs([])
        let idx = 0

        const interval = setInterval(() => {
            if (idx < logs.length) {
                setVisibleLogs(prev => [...prev, logs[idx]])
                idx++
            } else {
                clearInterval(interval)
            }
        }, 350)

        return () => clearInterval(interval)
    }, [logs, autoAnimate])

    useEffect(() => {
        if (containerRef.current) {
            containerRef.current.scrollTop = containerRef.current.scrollHeight
        }
    }, [visibleLogs])

    const getStatusIcon = (status) => {
        if (status === 'complete') return <CheckCircle className="w-3.5 h-3.5 text-accent-emerald shrink-0" />
        if (status === 'running') return <Loader className="w-3.5 h-3.5 text-accent-amber animate-spin shrink-0" />
        return <Clock className="w-3.5 h-3.5 text-text-muted shrink-0" />
    }

    const getAgentColor = (agent) => {
        const colors = {
            'Data Architect': '#6366f1',
            'Sentiment Miner': '#f59e0b',
            'Creative Director': '#8b5cf6',
            'Orchestrator': '#10b981',
            'SMTP Gateway': '#06b6d4',
            'Instagram API': '#f43f5e',
            'WhatsApp API': '#10b981',
            'Campaign Tracker': '#f59e0b',
        }
        return colors[agent] || '#94a3b8'
    }

    return (
        <div className="terminal">
            <div className="terminal-header">
                <div className="terminal-dots">
                    <div className="terminal-dot" style={{ background: '#f43f5e' }} />
                    <div className="terminal-dot" style={{ background: '#f59e0b' }} />
                    <div className="terminal-dot" style={{ background: '#10b981' }} />
                </div>
                <Terminal className="w-3.5 h-3.5 text-accent-emerald" />
                <span className="text-xs text-accent-emerald font-medium">{title}</span>
            </div>
            <div className="terminal-body" ref={containerRef}>
                {visibleLogs.length === 0 && (
                    <div className="text-text-muted text-xs flex items-center gap-2">
                        <Loader className="w-3 h-3 animate-spin" />
                        Initializing agents...
                    </div>
                )}
                {visibleLogs.map((log, i) => (
                    <div
                        key={i}
                        className="flex items-start gap-2 py-0.5"
                        style={{ animation: autoAnimate ? 'fadeInUp 0.3s ease-out' : 'none' }}
                    >
                        {getStatusIcon(log.status)}
                        <span className="text-text-muted">[{log.timestamp}]</span>
                        <span className="font-semibold" style={{ color: getAgentColor(log.agent) }}>
                            [{log.agent}]
                        </span>
                        <span className={log.status === 'complete' ? 'text-text-primary' : 'text-text-secondary'}>
                            {log.action}
                        </span>
                    </div>
                ))}
                {visibleLogs.length > 0 && visibleLogs.length < logs.length && (
                    <div className="flex items-center gap-2 text-text-muted mt-1">
                        <div className="w-1.5 h-1.5 rounded-full bg-accent-emerald animate-pulse" />
                        <span className="text-xs">Processing...</span>
                    </div>
                )}
            </div>
        </div>
    )
}
