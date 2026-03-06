import { useState, useEffect, useCallback } from 'react'
import {
  LayoutDashboard,
  AlertTriangle,
  Palette,
  Sparkles,
  Activity,
  ChevronRight,
  Zap,
} from 'lucide-react'
import CommandCenter from './components/CommandCenter'
import AtRiskFeed from './components/AtRiskFeed'
import CreativeSandbox from './components/CreativeSandbox'
import './App.css'

const NAV_ITEMS = [
  { id: 'command', label: 'Command Center', icon: LayoutDashboard, color: '#6366f1' },
  { id: 'atrisk', label: 'At-Risk Feed', icon: AlertTriangle, color: '#f43f5e' },
  { id: 'creative', label: 'Creative Sandbox', icon: Palette, color: '#8b5cf6' },
]

function App() {
  const [activeView, setActiveView] = useState('command')
  const [pipelineData, setPipelineData] = useState(null)
  const [loading, setLoading] = useState(true)

  const fetchPipeline = useCallback(async () => {
    try {
      setLoading(true)
      const res = await fetch('/api/pipeline')
      const data = await res.json()
      setPipelineData(data)
    } catch (err) {
      console.error('Pipeline fetch failed:', err)
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    fetchPipeline()
  }, [fetchPipeline])

  const renderView = () => {
    if (loading || !pipelineData) {
      return (
        <div className="flex items-center justify-center h-full">
          <div className="text-center">
            <div className="inline-flex items-center gap-3 px-6 py-4 glass-card">
              <Activity className="w-5 h-5 text-accent-primary animate-spin" />
              <span className="text-text-secondary font-medium">Agents initializing pipeline...</span>
            </div>
          </div>
        </div>
      )
    }

    switch (activeView) {
      case 'command':
        return <CommandCenter data={pipelineData} />
      case 'atrisk':
        return <AtRiskFeed data={pipelineData} />
      case 'creative':
        return <CreativeSandbox data={pipelineData} />
      default:
        return <CommandCenter data={pipelineData} />
    }
  }

  return (
    <div className="flex h-screen">
      {/* Sidebar */}
      <aside className="glass-sidebar w-[260px] flex flex-col p-4 shrink-0">
        {/* Logo */}
        <div className="flex items-center gap-3 px-3 py-4 mb-6">
          <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-accent-primary to-accent-secondary flex items-center justify-center">
            <Zap className="w-5 h-5 text-white" />
          </div>
          <div>
            <h1 className="text-lg font-bold text-text-primary tracking-tight">LTV-Genius</h1>
            <p className="text-xs text-text-muted">Agentic CLV Platform</p>
          </div>
        </div>

        {/* Navigation */}
        <nav className="flex flex-col gap-1 flex-1">
          {NAV_ITEMS.map((item) => {
            const Icon = item.icon
            const isActive = activeView === item.id
            return (
              <button
                key={item.id}
                onClick={() => setActiveView(item.id)}
                className={`flex items-center gap-3 px-4 py-3 rounded-xl text-left transition-all duration-200 ${isActive
                    ? 'tab-active'
                    : 'tab-inactive'
                  }`}
              >
                <Icon className="w-5 h-5" style={{ color: isActive ? item.color : undefined }} />
                <span className="font-medium text-sm">{item.label}</span>
                {isActive && <ChevronRight className="w-4 h-4 ml-auto opacity-50" />}
              </button>
            )
          })}
        </nav>

        {/* Agent Status */}
        <div className="glass-card-static p-4 mt-4">
          <div className="flex items-center gap-2 mb-3">
            <Sparkles className="w-4 h-4 text-accent-primary" />
            <span className="text-xs font-semibold text-text-secondary uppercase tracking-wider">Agent Status</span>
          </div>
          <div className="space-y-2">
            {['Data Architect', 'Sentiment Miner', 'Creative Director', 'Orchestrator'].map((agent, i) => (
              <div key={agent} className="flex items-center gap-2">
                <div className="w-2 h-2 rounded-full bg-accent-emerald animate-pulse" />
                <span className="text-xs text-text-muted">{agent}</span>
              </div>
            ))}
          </div>
        </div>
      </aside>

      {/* Main Content */}
      <main className="flex-1 overflow-y-auto p-6">
        {renderView()}
      </main>
    </div>
  )
}

export default App
