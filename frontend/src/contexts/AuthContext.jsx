import { createContext, useState, useContext, useEffect } from 'react'
import api from '../services/api'

const AuthContext = createContext(null)

export const useAuth = () => {
  const context = useContext(AuthContext)
  if (!context) {
    throw new Error('useAuth must be used within AuthProvider')
  }
  return context
}

export const AuthProvider = ({ children }) => {
  const [user, setUser] = useState(null)
  const [token, setToken] = useState(localStorage.getItem('token'))
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    if (token) {
      api.defaults.headers.common['Authorization'] = `Bearer ${token}`
      fetchUser()
    } else {
      setLoading(false)
    }
  }, [token])

  const fetchUser = async () => {
    try {
      const response = await api.get('/api/v1/auth/me')
      setUser(response.data)
    } catch (error) {
      localStorage.removeItem('token')
      setToken(null)
      delete api.defaults.headers.common['Authorization']
    } finally {
      setLoading(false)
    }
  }

  const login = async (email, password) => {
    try {
      console.log('Attempting login for:', email)
      const response = await api.post('/api/v1/auth/login', { email, password })
      const { access_token } = response.data
      setToken(access_token)
      localStorage.setItem('token', access_token)
      api.defaults.headers.common['Authorization'] = `Bearer ${access_token}`
      await fetchUser()
      return { success: true }
    } catch (error) {
      console.error('Login error:', error)
      console.error('Login error code:', error.code)
      console.error('Login error message:', error.message)
      console.error('Login error response:', error.response)
      
      let errorMessage = 'Login failed'
      
      // Check for connection errors (backend not running)
      if (
        error.code === 'ECONNREFUSED' || 
        error.code === 'ENOTFOUND' || 
        error.code === 'ERR_NETWORK' ||
        error.code === 'ERR_CONNECTION_REFUSED' ||
        error.message?.includes('CONNECTION_REFUSED') ||
        error.message?.includes('Failed to fetch') ||
        error.message?.includes('Network Error')
      ) {
        errorMessage = 'Cannot connect to backend server. Make sure the backend is running on http://localhost:8000'
      } else if (error.code === 'ETIMEDOUT' || error.message?.includes('timeout')) {
        errorMessage = 'Connection timeout. Backend is not responding.'
      } else if (error.response) {
        errorMessage = error.response.data?.detail || error.response.data?.message || 'Login failed'
        
        if (error.response.status === 401) {
          if (errorMessage.includes('Incorrect email or password')) {
            errorMessage = 'Incorrect email or password. Please check your credentials.'
          } else {
            errorMessage = 'Authentication failed. Please check your email and password.'
          }
        } else if (error.response.status === 403) {
          errorMessage = 'Your account is inactive. Please contact support.'
        } else if (error.response.status === 503) {
          errorMessage = 'Database connection error. Please check your database configuration.'
        }
      } else if (error.message) {
        errorMessage = `Network error: ${error.message}`
      }
      
      return {
        success: false,
        error: errorMessage
      }
    }
  }

  const register = async (email, password, fullName) => {
    try {
      const response = await api.post('/api/v1/auth/register', {
        email,
        password,
        full_name: fullName
      })
      return { success: true }
    } catch (error) {
      console.error('Registration error:', error)
      
      let errorMessage = 'Registration failed'
      
      if (error.code === 'ECONNREFUSED' || error.code === 'ENOTFOUND') {
        errorMessage = 'Cannot connect to backend server. Make sure the backend is running on http://localhost:8000'
      } else if (error.code === 'ETIMEDOUT' || error.message.includes('timeout')) {
        errorMessage = 'Connection timeout. Backend is not responding.'
      } else if (error.response) {
        errorMessage = error.response.data?.detail || error.response.data?.message || 'Registration failed'
        
        // Handle specific error cases
        if (error.response.status === 400) {
          if (errorMessage.includes('already registered') || errorMessage.includes('already exists')) {
            errorMessage = 'This email is already registered. Please login instead.'
          }
        } else if (error.response.status === 503) {
          errorMessage = 'Database connection error. Please check your database configuration.'
        }
      } else if (error.message) {
        errorMessage = `Network error: ${error.message}`
      }
      
      return {
        success: false,
        error: errorMessage
      }
    }
  }

  const logout = () => {
    setToken(null)
    setUser(null)
    localStorage.removeItem('token')
    delete api.defaults.headers.common['Authorization']
  }

  return (
    <AuthContext.Provider value={{ user, token, login, register, logout, loading }}>
      {children}
    </AuthContext.Provider>
  )
}

