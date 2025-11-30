const { contextBridge, ipcRenderer } = require('electron')

// Expose protected methods that allow the renderer process to use
// the ipcRenderer without exposing the entire object
contextBridge.exposeInMainWorld('electronAPI', {
  // Auth methods
  login: (credentials) => ipcRenderer.invoke('auth:login', credentials),
  register: (data) => ipcRenderer.invoke('auth:register', data),
  getUser: () => ipcRenderer.invoke('auth:getUser'),
  logout: () => ipcRenderer.invoke('auth:logout'),

  // URL analysis
  analyzeUrl: (url, submissionMethod) => ipcRenderer.invoke('url:analyze', { url, submissionMethod }),

  // App info
  getVersion: () => ipcRenderer.invoke('app:getVersion'),
  showMessageBox: (options) => ipcRenderer.invoke('app:showMessageBox', options),
})

