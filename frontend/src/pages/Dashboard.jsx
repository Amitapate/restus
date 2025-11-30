import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { useAuth } from '../contexts/AuthContext'
import api from '../services/api'

export default function Dashboard() {
  const { user, loading } = useAuth()
  const navigate = useNavigate()
  const [stats, setStats] = useState(null)
  const [loadingStats, setLoadingStats] = useState(true)

  useEffect(() => {
    if (!loading && !user) {
      navigate('/login')
    }
  }, [user, loading, navigate])

  useEffect(() => {
    if (user) {
      fetchStats()
    }
  }, [user])

  const fetchStats = async () => {
    try {
      const response = await api.get('/api/v1/analytics/stats?days=30')
      setStats(response.data)
    } catch (err) {
      console.error('Error fetching stats:', err)
    } finally {
      setLoadingStats(false)
    }
  }

  const handleExport = async (format = 'csv') => {
    try {
      const response = await api.get(`/api/v1/urls/export?format=${format}`, {
        responseType: 'blob',
      })
      
      const blob = new Blob([response.data])
      const url = window.URL.createObjectURL(blob)
      const a = document.createElement('a')
      a.href = url
      a.download = `analyses_${new Date().toISOString().split('T')[0]}.${format}`
      document.body.appendChild(a)
      a.click()
      window.URL.revokeObjectURL(url)
      document.body.removeChild(a)
    } catch (err) {
      console.error('Export error:', err)
      alert('Failed to export data')
    }
  }

  // --- MODIFIED LOADING SCREEN ---
  if (loading || loadingStats) {
    return (
      <div className="flex items-center justify-center min-h-screen bg-background-dark relative">
        <div className="absolute inset-0 bg-gradient-to-br from-background-dark via-background-dark to-primary/20"></div>
        <div className="text-lg text-white relative z-10">Loading...</div>
      </div>
    )
  }

  if (!user) {
    return null
  }

  // --- GLASSMORHPISM CLASS ---
  const glassClass = "bg-gray-800/30 backdrop-blur-md border border-gray-600/50 rounded-lg shadow-xl p-6 transition-all duration-300 hover:shadow-2xl hover:border-primary/50"

  return (
    <div className="min-h-screen bg-background-dark relative">
      
      {/* BACKGROUND GRADIENT */}
      <div className="absolute inset-0 bg-gradient-to-br from-background-dark via-background-dark to-primary/20"></div>

      {/* CONTENT WRAPPER */}
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 relative z-10">
        
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-white">Dashboard</h1>
          <p className="mt-2 text-gray-300">Welcome back, {user.email}!</p>
        </div>

        {/* Statistics Cards */}
        {stats && (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
            <div className={glassClass}> {/* APPLIED GLASS CLASS */}
              <h3 className="text-sm font-medium text-gray-400 mb-2">Total Analyses</h3>
              <p className="text-3xl font-bold text-white">{stats.total_analyses}</p>
              <p className="text-sm text-gray-400 mt-1">Last 30 days</p>
            </div>

            <div className={glassClass}> {/* APPLIED GLASS CLASS */}
              <h3 className="text-sm font-medium text-gray-400 mb-2">Phishing Detected</h3>
              <p className="text-3xl font-bold text-red-400">{stats.phishing_count}</p>
              <p className="text-sm text-gray-400 mt-1">{stats.phishing_rate}% of total</p>
            </div>

            <div className={glassClass}> {/* APPLIED GLASS CLASS */}
              <h3 className="text-sm font-medium text-gray-400 mb-2">Average Risk Score</h3>
              <p className="text-3xl font-bold text-white">{(stats.average_risk_score * 100).toFixed(1)}%</p>
              <p className="text-sm text-gray-400 mt-1">Across all analyses</p>
            </div>

            <div className={glassClass}> {/* APPLIED GLASS CLASS */}
              <h3 className="text-sm font-medium text-gray-400 mb-2">High Risk URLs</h3>
              <p className="text-3xl font-bold text-red-400">{stats.high_risk_count}</p>
              <p className="text-sm text-gray-400 mt-1">Risk score ≥ 70%</p>
            </div>
          </div>
        )}

        {/* Risk Distribution */}
        {stats && (
          <div className={glassClass + " mb-8"}> {/* APPLIED GLASS CLASS */}
            <h2 className="text-xl font-bold text-white mb-4">Risk Distribution</h2>
            <div className="grid grid-cols-3 gap-4">
              <div className="text-center">
                <div className="text-2xl font-bold text-red-400">{stats.high_risk_count}</div>
                <div className="text-sm text-gray-300">High Risk</div>
                <div className="text-xs text-gray-400">≥ 70%</div>
              </div>
              <div className="text-center">
                <div className="text-2xl font-bold text-yellow-400">{stats.medium_risk_count}</div>
                <div className="text-sm text-gray-300">Medium Risk</div>
                <div className="text-xs text-gray-400">40-69%</div>
              </div>
              <div className="text-center">
                <div className="text-2xl font-bold text-green-400">{stats.low_risk_count}</div>
                <div className="text-sm text-gray-300">Low Risk</div>
                <div className="text-xs text-gray-400">&lt; 40%</div>
              </div>
            </div>
          </div>
        )}

        {/* Quick Actions */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6 mb-8">
            {/* The individual action panels now use the glass class */}
          <div className={glassClass}> {/* APPLIED GLASS CLASS */}
            <h3 className="text-lg font-semibold text-white mb-2">Analyze URL</h3>
            <p className="text-gray-300 mb-4">Check if a URL is potentially phishing</p>
            <button
              onClick={() => navigate('/analyze')}
              className="w-full px-4 py-2 bg-primary text-white rounded-md hover:bg-primary/90 transition-colors"
            >
              Analyze Now
            </button>
          </div>

          <div className={glassClass}> {/* APPLIED GLASS CLASS */}
            <h3 className="text-lg font-semibold text-white mb-2">View History</h3>
            <p className="text-gray-300 mb-4">Browse your analysis history</p>
            <button
              onClick={() => navigate('/history')}
              className="w-full px-4 py-2 bg-primary text-white rounded-md hover:bg-primary/90 transition-colors"
            >
              View History
            </button>
          </div>

          <div className={glassClass}> {/* APPLIED GLASS CLASS */}
            <h3 className="text-lg font-semibold text-white mb-2">Export Data</h3>
            <p className="text-gray-300 mb-4">Download your analyses</p>
            <div className="flex gap-2">
              <button
                onClick={() => handleExport('csv')}
                className="flex-1 px-4 py-2 bg-gray-700 text-white rounded-md hover:bg-gray-600 transition-colors"
              >
                CSV
              </button>
              <button
                onClick={() => handleExport('json')}
                className="flex-1 px-4 py-2 bg-gray-700 text-white rounded-md hover:bg-gray-600 transition-colors"
              >
                JSON
              </button>
            </div>
          </div>
        </div>

        {/* Account Info */}
        <div className={glassClass}> {/* APPLIED GLASS CLASS */}
          <h3 className="text-lg font-semibold text-white mb-4">Your Account</h3>
          <div className="text-sm text-gray-300 space-y-2">
            <p>Email: {user.email}</p>
            <p>Role: {user.role}</p>
          </div>
        </div>

        {/* API Documentation Link */}
        <div className={"mt-6 " + glassClass}> {/* APPLIED GLASS CLASS */}
          <h3 className="text-lg font-semibold text-white mb-2">API Documentation</h3>
          <p className="text-gray-300 mb-4">View API docs and test endpoints</p>
          <a
            href="http://localhost:8000/docs"
            target="_blank"
            rel="noopener noreferrer"
            className="text-accent-safe hover:text-primary transition-colors text-sm"
          >
            Open API Docs →
          </a>
        </div>
      </div>
    </div>
  )
}