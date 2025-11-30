import { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import { useAuth } from '../contexts/AuthContext'
import api from '../services/api'

export default function History() {
  const { user, loading: authLoading } = useAuth()
  const navigate = useNavigate()
  const [analyses, setAnalyses] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [filters, setFilters] = useState({
    search: '',
    is_phishing: null,
    min_risk_score: null,
  })
  const [page, setPage] = useState(0)
  const limit = 20

  useEffect(() => {
    if (!authLoading && !user) {
      navigate('/login')
    }
  }, [user, authLoading, navigate])

  useEffect(() => {
    if (user) {
      fetchHistory()
    }
  }, [user, page, filters])

  const fetchHistory = async () => {
    setLoading(true)
    setError('')
    try {
      const params = new URLSearchParams({
        skip: (page * limit).toString(),
        limit: limit.toString(),
      })
      
      if (filters.search) {
        params.append('search', filters.search)
      }
      if (filters.is_phishing !== null) {
        params.append('is_phishing', filters.is_phishing.toString())
      }
      if (filters.min_risk_score !== null) {
        params.append('min_risk_score', filters.min_risk_score.toString())
      }

      const response = await api.get(`/api/v1/urls/history?${params.toString()}`)
      setAnalyses(response.data)
    } catch (err) {
      console.error('Error fetching history:', err)
      setError(err.response?.data?.detail || 'Failed to load analysis history')
    } finally {
      setLoading(false)
    }
  }

  const handleExport = async (format = 'csv') => {
    try {
      const params = new URLSearchParams({ format })
      if (filters.is_phishing !== null) {
        params.append('is_phishing', filters.is_phishing.toString())
      }

      const response = await api.get(`/api/v1/urls/export?${params.toString()}`, {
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

  const getRiskColor = (riskScore) => {
    if (riskScore >= 0.7) return 'text-red-300 bg-red-900/50 border border-red-700'
    if (riskScore >= 0.4) return 'text-yellow-300 bg-yellow-900/50 border border-yellow-700'
    return 'text-green-300 bg-green-900/50 border border-green-700'
  }

  const getRiskLabel = (riskScore) => {
    if (riskScore >= 0.7) return 'High Risk'
    if (riskScore >= 0.4) return 'Medium Risk'
    return 'Low Risk'
  }

  if (authLoading || loading) {
    return (
      <div className="flex items-center justify-center min-h-screen bg-background-dark relative">
        <div className="absolute inset-0 bg-gradient-to-br from-background-dark via-background-dark to-primary/20"></div>
        <div className="text-lg text-white z-10">Loading...</div>
      </div>
    )
  }

  if (!user) {
    return null
  }

  return (
    <div className="min-h-screen bg-background-dark relative">
      <div className="absolute inset-0 bg-gradient-to-br from-background-dark via-background-dark to-primary/20"></div>
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 relative z-10">
        <div className="mb-8 flex justify-between items-center">
          <div>
            <h1 className="text-3xl font-bold text-white">Analysis History</h1>
            <p className="mt-2 text-gray-300">View and manage your URL analysis history</p>
          </div>
        <div className="flex gap-2">
          <button
            onClick={() => handleExport('csv')}
            className="px-4 py-2 bg-gray-700 text-white rounded-md hover:bg-gray-600 transition-colors"
          >
            Export CSV
          </button>
          <button
            onClick={() => handleExport('json')}
            className="px-4 py-2 bg-gray-700 text-white rounded-md hover:bg-gray-600 transition-colors"
          >
            Export JSON
          </button>
        </div>
      </div>

      {/* Filters */}
      <div className="bg-gray-800/50 border border-gray-700 rounded-lg shadow-lg p-6 mb-6">
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
          <div>
            <label className="block text-sm font-medium text-gray-300 mb-2">Search URL</label>
            <input
              type="text"
              value={filters.search}
              onChange={(e) => setFilters({ ...filters, search: e.target.value })}
              placeholder="Search URLs..."
              className="w-full px-3 py-2 border border-gray-600 bg-gray-800/50 text-white placeholder-gray-400 rounded-md focus:outline-none focus:ring-primary focus:border-primary"
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-300 mb-2">Status</label>
            <select
              value={filters.is_phishing === null ? '' : filters.is_phishing.toString()}
              onChange={(e) => setFilters({ ...filters, is_phishing: e.target.value === '' ? null : e.target.value === 'true' })}
              className="w-full px-3 py-2 border border-gray-600 bg-gray-800/50 text-white rounded-md focus:outline-none focus:ring-primary focus:border-primary"
            >
              <option value="">All</option>
              <option value="true">Phishing</option>
              <option value="false">Legitimate</option>
            </select>
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-300 mb-2">Min Risk Score</label>
            <input
              type="number"
              min="0"
              max="1"
              step="0.1"
              value={filters.min_risk_score || ''}
              onChange={(e) => setFilters({ ...filters, min_risk_score: e.target.value ? parseFloat(e.target.value) : null })}
              placeholder="0.0 - 1.0"
              className="w-full px-3 py-2 border border-gray-600 bg-gray-800/50 text-white placeholder-gray-400 rounded-md focus:outline-none focus:ring-primary focus:border-primary"
            />
          </div>
          <div className="flex items-end">
            <button
              onClick={() => setFilters({ search: '', is_phishing: null, min_risk_score: null })}
              className="w-full px-4 py-2 bg-gray-700 text-white rounded-md hover:bg-gray-600 transition-colors"
            >
              Clear Filters
            </button>
          </div>
        </div>
      </div>

      {error && (
        <div className="mb-4 rounded-md bg-red-900/50 border border-red-700 p-4">
          <div className="text-sm text-red-200">{error}</div>
        </div>
      )}

      {/* Results */}
      {analyses.length === 0 ? (
        <div className="bg-gray-800/50 border border-gray-700 rounded-lg shadow-lg p-12 text-center">
          <p className="text-gray-400">No analysis history found. Start by analyzing a URL!</p>
          <button
            onClick={() => navigate('/analyze')}
            className="mt-4 px-4 py-2 bg-primary text-white rounded-md hover:bg-primary/90 transition-colors"
          >
            Analyze URL
          </button>
        </div>
      ) : (
        <div className="space-y-4">
          {analyses.map((analysis) => (
            <div key={analysis.url_id} className="bg-gray-800/50 border border-gray-700 rounded-lg shadow-lg p-6">
              <div className="flex justify-between items-start">
                <div className="flex-1">
                  <div className="flex items-center gap-4 mb-2">
                    <span className={`px-3 py-1 rounded-full text-sm font-medium ${getRiskColor(parseFloat(analysis.risk_score))}`}>
                      {getRiskLabel(parseFloat(analysis.risk_score))}
                    </span>
                    <span className={`px-3 py-1 rounded-full text-sm font-medium ${analysis.is_phishing ? 'bg-red-900/50 text-red-300 border border-red-700' : 'bg-green-900/50 text-green-300 border border-green-700'}`}>
                      {analysis.is_phishing ? '⚠️ Phishing' : '✅ Legitimate'}
                    </span>
                  </div>
                  <h3 className="text-lg font-semibold text-white mb-1">
                    <a href={analysis.url} target="_blank" rel="noopener noreferrer" className="hover:text-accent-safe transition-colors">
                      {analysis.url}
                    </a>
                  </h3>
                  {analysis.domain && (
                    <p className="text-sm text-gray-400 mb-2">Domain: {analysis.domain}</p>
                  )}
                  <div className="flex gap-4 text-sm text-gray-300">
                    <span>Risk Score: {(parseFloat(analysis.risk_score) * 100).toFixed(1)}%</span>
                    {analysis.confidence && (
                      <span>Confidence: {(parseFloat(analysis.confidence) * 100).toFixed(1)}%</span>
                    )}
                    <span>Date: {new Date(analysis.created_at).toLocaleDateString()}</span>
                  </div>
                </div>
                <button
                  onClick={() => navigate(`/analyze?url=${encodeURIComponent(analysis.url)}`)}
                  className="ml-4 px-4 py-2 bg-primary text-white rounded-md hover:bg-primary/90 transition-colors"
                >
                  View Details
                </button>
              </div>
            </div>
          ))}
        </div>
      )}

      {/* Pagination */}
      {analyses.length >= limit && (
        <div className="mt-6 flex justify-center gap-2">
          <button
            onClick={() => setPage(Math.max(0, page - 1))}
            disabled={page === 0}
            className="px-4 py-2 bg-gray-700 text-white rounded-md hover:bg-gray-600 disabled:opacity-50 transition-colors"
          >
            Previous
          </button>
          <span className="px-4 py-2 text-gray-300">Page {page + 1}</span>
          <button
            onClick={() => setPage(page + 1)}
            disabled={analyses.length < limit}
            className="px-4 py-2 bg-gray-700 text-white rounded-md hover:bg-gray-600 disabled:opacity-50 transition-colors"
          >
            Next
          </button>
        </div>
      )}
      </div>
    </div>
  )
}