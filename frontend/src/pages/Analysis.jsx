import { useState, useEffect } from 'react'
import { useNavigate, useSearchParams } from 'react-router-dom'
import { useAuth } from '../contexts/AuthContext'
import api from '../services/api'

export default function Analysis() {
  const { user, loading: authLoading } = useAuth()
  const navigate = useNavigate()
  const [searchParams] = useSearchParams()
  const [url, setUrl] = useState('')
  const [analyzing, setAnalyzing] = useState(false)
  const [error, setError] = useState('')
  const [result, setResult] = useState(null)
  const [showFeedback, setShowFeedback] = useState(false)
  const [feedbackType, setFeedbackType] = useState('')
  const [feedbackComment, setFeedbackComment] = useState('')
  const [submittingFeedback, setSubmittingFeedback] = useState(false)

  useEffect(() => {
    const urlParam = searchParams.get('url')
    if (urlParam) {
      setUrl(urlParam)
    }
  }, [searchParams])

  const handleSubmitFeedback = async () => {
    if (!result || !feedbackType) return

    setSubmittingFeedback(true)
    try {
      const analysisId = result.analyses && result.analyses.length > 0 ? result.analyses[0].id : null
      if (!analysisId) {
        alert('Analysis ID not found')
        return
      }

      await api.post('/api/v1/feedback', {
        analysis_id: analysisId,
        feedback_type: feedbackType,
        is_correct: feedbackType === 'correct',
        comment: feedbackComment,
      })

      alert('Thank you for your feedback!')
      setShowFeedback(false)
      setFeedbackType('')
      setFeedbackComment('')
    } catch (err) {
      console.error('Feedback error:', err)
      alert('Failed to submit feedback. Please try again.')
    } finally {
      setSubmittingFeedback(false)
    }
  }

  if (authLoading) {
    return (
      // Kept existing loading div's bg-background-dark for consistency
      <div className="flex items-center justify-center min-h-screen bg-background-dark">
        <div className="text-lg text-white">Loading...</div>
      </div>
    )
  }

  if (!user) {
    navigate('/login')
    return null
  }

  const handleAnalyze = async (e) => {
    e.preventDefault()
    setError('')
    setAnalyzing(true)
    setResult(null)

    try {
      console.log('Starting URL analysis for:', url)
      const response = await api.post('/api/v1/urls/analyze', {
        url: url,
        submission_method: 'web'
      })
      console.log('Analysis response:', response.data)
      setResult(response.data)
      setError('')
    } catch (err) {
      console.error('Analysis error:', err)
      console.error('Error response:', err.response)
      console.error('Error code:', err.code)
      console.error('Error message:', err.message)
      
      let errorMessage = 'Analysis failed'
      
      if (err.response?.status === 401) {
        errorMessage = 'Please login to analyze URLs. Redirecting to login...'
        setTimeout(() => navigate('/login'), 2000)
      } else if (err.response?.status === 403) {
        errorMessage = 'Access denied. Please check your account status.'
      } else if (err.response?.status === 503) {
        // Database connection error
        const detail = err.response?.data?.detail || 'Service unavailable'
        if (detail.includes('Database') || detail.includes('database')) {
          errorMessage = `Database connection error: ${detail}. Please check your database configuration in .env file.`
        } else {
          errorMessage = `Service unavailable: ${detail}`
        }
      } else if (err.code === 'ECONNREFUSED' || err.code === 'ENOTFOUND' || err.code === 'ERR_NETWORK' || err.code === 'ERR_CONNECTION_REFUSED') {
        errorMessage = 'Cannot connect to backend server. Make sure the backend is running on http://localhost:8000'
      } else if (err.code === 'ETIMEDOUT' || err.message?.includes('timeout')) {
        errorMessage = 'Request timed out. The URL might be too slow to analyze.'
      } else if (err.response?.data?.detail) {
        errorMessage = err.response.data.detail
      } else if (err.message) {
        errorMessage = `Error: ${err.message}`
      }
      
      setError(errorMessage)
      setResult(null)
    } finally {
      setAnalyzing(false)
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

  return (
    // START: Added Login.jsx background theme
    <div className="min-h-screen relative bg-background-dark"> 
      <div className="absolute inset-0 bg-gradient-to-br from-background-dark via-background-dark to-primary/20"></div>
      <div className="relative z-10">
        <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
          <div className="mb-8">
            <h1 className="text-3xl font-bold text-white">URL Analysis</h1>
            <p className="mt-2 text-gray-300">Analyze URLs for phishing threats</p>
          </div>

          <form onSubmit={handleAnalyze} className="bg-gray-800/50 border border-gray-700 rounded-lg shadow-lg p-6 mb-6">
            <div className="mb-4">
              <label htmlFor="url" className="block text-sm font-medium text-gray-300 mb-2">
                Enter URL to analyze
              </label>
              <input
                type="url"
                id="url"
                required
                className="w-full px-4 py-2 border border-gray-600 bg-gray-800/50 text-white placeholder-gray-400 rounded-md focus:outline-none focus:ring-primary focus:border-primary"
                placeholder="https://example.com"
                value={url}
                onChange={(e) => setUrl(e.target.value)}
              />
            </div>

            {error && (
              <div className="mb-4 rounded-md bg-red-900/50 border border-red-700 p-4">
                <div className="text-sm text-red-200">{error}</div>
              </div>
            )}

            <button
              type="submit"
              disabled={analyzing}
              className="w-full px-4 py-2 bg-primary text-white rounded-md hover:bg-primary/90 disabled:opacity-50 transition-colors"
            >
              {analyzing ? 'Analyzing...' : 'Analyze URL'}
            </button>
          </form>

        {result && (
          <div className="bg-gray-800/50 border border-gray-700 rounded-lg shadow-lg p-6">
            <h2 className="text-2xl font-bold text-white mb-4">Analysis Results</h2>
            
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-6">
              <div className={`p-4 rounded-lg ${getRiskColor(parseFloat(result.risk_score))}`}>
                <div className="text-sm font-medium">Risk Level</div>
                <div className="text-2xl font-bold mt-1">{getRiskLabel(parseFloat(result.risk_score))}</div>
                <div className="text-sm mt-1">Score: {(parseFloat(result.risk_score) * 100).toFixed(1)}%</div>
              </div>

              <div className="p-4 rounded-lg bg-gray-700/50 border border-gray-600">
                <div className="text-sm font-medium text-gray-300">Classification</div>
                <div className={`text-2xl font-bold mt-1 ${result.is_phishing ? 'text-red-400' : 'text-green-400'}`}>
                  {result.is_phishing ? '⚠️ Phishing' : '✅ Legitimate'}
                </div>
                {result.confidence && (
                  <div className="text-sm text-gray-400 mt-1">
                    Confidence: {(parseFloat(result.confidence) * 100).toFixed(1)}%
                  </div>
                )}
              </div>
            </div>

            {result.evasion_score && parseFloat(result.evasion_score) > 0 && (
              <div className="mb-6 p-4 bg-orange-900/50 border border-orange-700 rounded-lg">
                <div className="text-sm font-medium text-orange-300">Evasion Detection</div>
                <div className="text-lg font-semibold text-orange-200 mt-1">
                  Evasion Score: {(parseFloat(result.evasion_score) * 100).toFixed(1)}%
                </div>
                <div className="text-sm text-orange-300 mt-2">
                  Suspicious evasion techniques detected (homoglyphs, encoding manipulation, etc.)
                </div>
              </div>
            )}

            <div className="mb-4">
              <h3 className="text-lg font-semibold text-white mb-2">URL Details</h3>
              <div className="bg-gray-700/50 border border-gray-600 p-4 rounded-lg">
                <div className="text-sm text-gray-400 mb-1">URL:</div>
                <div className="font-mono text-sm break-all text-gray-200">{result.url}</div>
                {result.domain && (
                  <>
                    <div className="text-sm text-gray-400 mt-3 mb-1">Domain:</div>
                    <div className="font-mono text-sm text-gray-200">{result.domain}</div>
                  </>
                )}
              </div>
            </div>

            {result.explanation && (
              <div className="mb-4">
                <h3 className="text-lg font-semibold text-white mb-2">Explanation</h3>
                <div className="bg-primary/10 border border-primary/30 p-4 rounded-lg">
                  <p className="text-sm text-gray-300">{result.explanation.explanation || result.explanation}</p>
                </div>
              </div>
            )}

            {/* Feedback Section */}
            <div className="mb-4 border-t border-gray-700 pt-4">
              <button
                onClick={() => setShowFeedback(!showFeedback)}
                className="text-sm text-accent-safe hover:text-primary transition-colors"
              >
                {showFeedback ? 'Hide' : 'Provide'} Feedback
              </button>

              {showFeedback && (
                <div className="mt-4 bg-gray-700/50 border border-gray-600 p-4 rounded-lg">
                  <h4 className="text-sm font-semibold text-white mb-3">Was this analysis correct?</h4>
                  <div className="space-y-2 mb-4">
                    <label className="flex items-center">
                      <input
                        type="radio"
                        name="feedback"
                        value="correct"
                        checked={feedbackType === 'correct'}
                        onChange={(e) => setFeedbackType(e.target.value)}
                        className="mr-2"
                      />
                      <span className="text-sm text-gray-300">Correct - The prediction was accurate</span>
                    </label>
                    <label className="flex items-center">
                      <input
                        type="radio"
                        name="feedback"
                        value="false_positive"
                        checked={feedbackType === 'false_positive'}
                        onChange={(e) => setFeedbackType(e.target.value)}
                        className="mr-2"
                      />
                      <span className="text-sm text-gray-300">False Positive - Legitimate URL marked as phishing</span>
                    </label>
                    <label className="flex items-center">
                      <input
                        type="radio"
                        name="feedback"
                        value="false_negative"
                        checked={feedbackType === 'false_negative'}
                        onChange={(e) => setFeedbackType(e.target.value)}
                        className="mr-2"
                      />
                      <span className="text-sm text-gray-300">False Negative - Phishing URL marked as legitimate</span>
                    </label>
                  </div>
                  <textarea
                    value={feedbackComment}
                    onChange={(e) => setFeedbackComment(e.target.value)}
                    placeholder="Additional comments (optional)..."
                    className="w-full px-3 py-2 border border-gray-600 bg-gray-800/50 text-white placeholder-gray-400 rounded-md mb-3 focus:outline-none focus:ring-primary focus:border-primary"
                    rows={3}
                  />
                  <button
                    onClick={handleSubmitFeedback}
                    disabled={!feedbackType || submittingFeedback}
                    className="px-4 py-2 bg-primary text-white rounded-md hover:bg-primary/90 disabled:opacity-50 transition-colors"
                  >
                    {submittingFeedback ? 'Submitting...' : 'Submit Feedback'}
                  </button>
                </div>
              )}
            </div>
          </div>
        )}
      </div>
      </div>
    </div>
    // END: Added Login.jsx background theme
  )
}