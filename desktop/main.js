const { app, BrowserWindow, ipcMain, dialog } = require('electron')
const path = require('path')
const axios = require('axios')

let mainWindow
let token = null

const API_URL = process.env.API_URL || 'http://localhost:8000'

// Keep API client instance
const api = axios.create({
  baseURL: API_URL,
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: 10000, // 10 second timeout
  validateStatus: function (status) {
    return status < 500; // Don't throw for 4xx errors
  },
})

// Update API token when user logs in
function setAuthToken(newToken) {
  token = newToken
  if (token) {
    api.defaults.headers.common['Authorization'] = `Bearer ${token}`
  } else {
    delete api.defaults.headers.common['Authorization']
  }
}

function createWindow() {
  mainWindow = new BrowserWindow({
    width: 1200,
    height: 800,
    webPreferences: {
      preload: path.join(__dirname, 'preload.js'),
      nodeIntegration: false,
      contextIsolation: true,
    },
    icon: path.join(__dirname, 'assets', 'icon.png'),
  })

  mainWindow.loadFile('renderer/index.html')

  // Open DevTools in development
  if (process.env.NODE_ENV === 'development') {
    mainWindow.webContents.openDevTools()
  }
}

app.whenReady().then(() => {
  createWindow()

  app.on('activate', () => {
    if (BrowserWindow.getAllWindows().length === 0) {
      createWindow()
    }
  })
})

app.on('window-all-closed', () => {
  if (process.platform !== 'darwin') {
    app.quit()
  }
})

// IPC Handlers for API communication

// Authentication
ipcMain.handle('auth:login', async (event, { email, password }) => {
  try {
    console.log(`[Login] Attempting to connect to: ${API_URL}`)
    const response = await api.post('/api/v1/auth/login', { email, password })
    
    if (response.status >= 200 && response.status < 300) {
      const { access_token } = response.data
      setAuthToken(access_token)
      return { success: true, token: access_token }
    } else {
      return {
        success: false,
        error: response.data?.detail || 'Login failed',
      }
    }
  } catch (error) {
    console.error('[Login] Error:', error.message, error.code)
    let errorMessage = 'Login failed'
    
    if (error.code === 'ECONNREFUSED' || error.code === 'ENOTFOUND') {
      errorMessage = `Cannot connect to backend server at ${API_URL}. Make sure the backend is running.`
    } else if (error.code === 'ETIMEDOUT') {
      errorMessage = 'Connection timeout. Backend is not responding.'
    } else if (error.response) {
      errorMessage = error.response.data?.detail || 'Login failed'
    } else {
      errorMessage = error.message || 'Login failed'
    }
    
    return {
      success: false,
      error: errorMessage,
    }
  }
})

ipcMain.handle('auth:register', async (event, { email, password, fullName }) => {
  try {
    // First, test backend connectivity
    console.log(`[Registration] Attempting to connect to: ${API_URL}`)
    
    const response = await api.post('/api/v1/auth/register', {
      email,
      password,
      full_name: fullName,
    })
    
    // Check response status
    if (response.status >= 200 && response.status < 300) {
      return { success: true }
    } else {
      // Handle 4xx responses
      const errorMessage = response.data?.detail || response.data?.message || 'Registration failed'
      return {
        success: false,
        error: errorMessage,
      }
    }
  } catch (error) {
    // Enhanced error handling
    console.error('[Registration] Error:', error.message)
    console.error('[Registration] Error code:', error.code)
    console.error('[Registration] Error response:', error.response?.data)
    console.error('[Registration] Full error:', error)
    
    let errorMessage = 'Registration failed'
    
    if (error.code === 'ECONNREFUSED') {
      errorMessage = `Cannot connect to backend server at ${API_URL}. Make sure the backend is running on http://localhost:8000`
    } else if (error.code === 'ENOTFOUND' || error.code === 'EAI_AGAIN') {
      errorMessage = `Cannot resolve backend server address. Check if ${API_URL} is correct.`
    } else if (error.code === 'ETIMEDOUT' || error.message.includes('timeout')) {
      errorMessage = `Connection timeout. Backend at ${API_URL} is not responding.`
    } else if (error.response) {
      // Server responded with error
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
      error: errorMessage,
    }
  }
})

ipcMain.handle('auth:getUser', async () => {
  try {
    if (!token) {
      return { success: false, error: 'Not authenticated' }
    }
    const response = await api.get('/api/v1/auth/me')
    return { success: true, user: response.data }
  } catch (error) {
    setAuthToken(null)
    return { success: false, error: 'Authentication failed' }
  }
})

ipcMain.handle('auth:logout', () => {
  setAuthToken(null)
  return { success: true }
})

// URL Analysis
ipcMain.handle('url:analyze', async (event, { url, submissionMethod = 'desktop' }) => {
  try {
    if (!token) {
      return { success: false, error: 'Please login first' }
    }
    const response = await api.post('/api/v1/urls/analyze', {
      url,
      submission_method: submissionMethod,
    })
    return { success: true, data: response.data }
  } catch (error) {
    return {
      success: false,
      error: error.response?.data?.detail || 'Analysis failed',
    }
  }
})

// System information
ipcMain.handle('app:getVersion', () => {
  return app.getVersion()
})

ipcMain.handle('app:showMessageBox', async (event, options) => {
  const result = await dialog.showMessageBox(mainWindow, options)
  return result
})

