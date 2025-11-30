// State management
let currentUser = null
let isAuthenticated = false

// DOM Elements
const loginBtn = document.getElementById('loginBtn')
const registerBtn = document.getElementById('registerBtn')
const logoutBtn = document.getElementById('logoutBtn')
const getStartedBtn = document.getElementById('getStartedBtn')
const loginModal = document.getElementById('loginModal')
const registerModal = document.getElementById('registerModal')
const dashboard = document.getElementById('dashboard')
const landingPage = document.getElementById('landingPage')
const navbarActions = document.getElementById('navbarActions')
const userEmail = document.getElementById('userEmail')
const analyzeBtn = document.getElementById('analyzeBtn')
const urlInput = document.getElementById('urlInput')

// Check if Electron API is available
if (typeof window.electronAPI === 'undefined') {
    console.error('Electron API not available')
}

// Initialize
document.addEventListener('DOMContentLoaded', async () => {
    await checkAuth()
    setupEventListeners()
})

async function checkAuth() {
    try {
        const result = await window.electronAPI.getUser()
        if (result.success) {
            currentUser = result.user
            isAuthenticated = true
            showDashboard()
        } else {
            showLandingPage()
        }
    } catch (error) {
        console.error('Auth check failed:', error)
        showLandingPage()
    }
}

function setupEventListeners() {
    // Modal triggers
    loginBtn?.addEventListener('click', () => showModal('login'))
    registerBtn?.addEventListener('click', () => showModal('register'))
    getStartedBtn?.addEventListener('click', () => showModal('register'))
    logoutBtn?.addEventListener('click', handleLogout)

    // Modal close
    document.querySelectorAll('.close').forEach(closeBtn => {
        closeBtn.addEventListener('click', () => {
            loginModal.classList.add('hidden')
            registerModal.classList.add('hidden')
        })
    })

    // Click outside modal to close
    loginModal.addEventListener('click', (e) => {
        if (e.target === loginModal) {
            loginModal.classList.add('hidden')
        }
    })
    registerModal.addEventListener('click', (e) => {
        if (e.target === registerModal) {
            registerModal.classList.add('hidden')
        }
    })

    // Forms
    document.getElementById('loginForm')?.addEventListener('submit', handleLogin)
    document.getElementById('registerForm')?.addEventListener('submit', handleRegister)

    // Analysis
    analyzeBtn?.addEventListener('click', handleAnalyze)
    urlInput?.addEventListener('keypress', (e) => {
        if (e.key === 'Enter') {
            handleAnalyze()
        }
    })
}

function showModal(type) {
    loginModal.classList.add('hidden')
    registerModal.classList.add('hidden')
    
    if (type === 'login') {
        loginModal.classList.remove('hidden')
    } else {
        registerModal.classList.remove('hidden')
    }
}

async function handleLogin(e) {
    e.preventDefault()
    const email = document.getElementById('loginEmail').value
    const password = document.getElementById('loginPassword').value
    const errorDiv = document.getElementById('loginError')

    errorDiv.classList.add('hidden')

    try {
        const result = await window.electronAPI.login({ email, password })
        if (result.success) {
            currentUser = await (await window.electronAPI.getUser()).user
            isAuthenticated = true
            loginModal.classList.add('hidden')
            showDashboard()
        } else {
            errorDiv.textContent = result.error
            errorDiv.classList.remove('hidden')
        }
    } catch (error) {
        errorDiv.textContent = 'Login failed. Please try again.'
        errorDiv.classList.remove('hidden')
    }
}

async function handleRegister(e) {
    e.preventDefault()
    const name = document.getElementById('registerName').value
    const email = document.getElementById('registerEmail').value
    const password = document.getElementById('registerPassword').value
    const errorDiv = document.getElementById('registerError')

    errorDiv.classList.add('hidden')

    try {
        console.log('Attempting registration:', { email, name })
        const result = await window.electronAPI.register({ email, password, fullName: name })
        console.log('Registration result:', result)
        if (result.success) {
            await window.electronAPI.showMessageBox({
                type: 'info',
                title: 'Registration Successful',
                message: 'Account created! Please login.',
            })
            registerModal.classList.add('hidden')
            showModal('login')
        } else {
            console.error('Registration failed:', result.error)
            errorDiv.textContent = result.error || 'Registration failed. Please try again.'
            errorDiv.classList.remove('hidden')
        }
    } catch (error) {
        console.error('Registration error:', error)
        errorDiv.textContent = error.message || 'Registration failed. Please check console for details.'
        errorDiv.classList.remove('hidden')
    }
}

async function handleLogout() {
    await window.electronAPI.logout()
    currentUser = null
    isAuthenticated = false
    showLandingPage()
}

function showDashboard() {
    landingPage.classList.add('hidden')
    dashboard.classList.remove('hidden')
    navbarActions.innerHTML = `
        <span style="margin-right: 1rem; color: #666;">${currentUser?.email || ''}</span>
        <button id="logoutBtn" class="btn btn-secondary">Logout</button>
    `
    document.getElementById('logoutBtn').addEventListener('click', handleLogout)
    if (currentUser) {
        userEmail.textContent = currentUser.email
    }
}

function showLandingPage() {
    dashboard.classList.add('hidden')
    landingPage.classList.remove('hidden')
    navbarActions.innerHTML = `
        <button id="loginBtn" class="btn btn-secondary">Login</button>
        <button id="registerBtn" class="btn btn-primary">Register</button>
    `
    document.getElementById('loginBtn').addEventListener('click', () => showModal('login'))
    document.getElementById('registerBtn').addEventListener('click', () => showModal('register'))
}

async function handleAnalyze() {
    const url = urlInput.value.trim()
    if (!url) {
        showError('Please enter a URL')
        return
    }

    // Hide previous results
    document.getElementById('results').classList.add('hidden')
    document.getElementById('errorState').classList.add('hidden')

    // Show loading
    document.getElementById('loadingState').classList.remove('hidden')
    analyzeBtn.disabled = true

    try {
        const result = await window.electronAPI.analyzeUrl(url, 'desktop')
        
        if (result.success) {
            displayResults(result.data)
        } else {
            showError(result.error || 'Analysis failed')
        }
    } catch (error) {
        showError('Failed to analyze URL. Make sure the backend is running.')
    } finally {
        document.getElementById('loadingState').classList.add('hidden')
        analyzeBtn.disabled = false
    }
}

function displayResults(data) {
    const riskScore = parseFloat(data.risk_score)
    const isPhishing = data.is_phishing
    const confidence = data.confidence ? parseFloat(data.confidence) : null

    // Risk Card
    const riskCard = document.getElementById('riskCard')
    const riskValue = document.getElementById('riskValue')
    const riskScoreDisplay = document.getElementById('riskScore')
    
    let riskClass = 'risk-low'
    let riskLabel = 'Low Risk'
    
    if (riskScore >= 0.7) {
        riskClass = 'risk-high'
        riskLabel = 'High Risk'
    } else if (riskScore >= 0.4) {
        riskClass = 'risk-medium'
        riskLabel = 'Medium Risk'
    }
    
    riskCard.className = `metric-card ${riskClass}`
    riskValue.textContent = riskLabel
    riskScoreDisplay.textContent = `Score: ${(riskScore * 100).toFixed(1)}%`

    // Classification Card
    const classificationValue = document.getElementById('classificationValue')
    const confidenceDetail = document.getElementById('confidenceDetail')
    
    classificationValue.textContent = isPhishing ? '⚠️ Phishing' : '✅ Legitimate'
    classificationValue.style.color = isPhishing ? '#dc2626' : '#059669'
    
    if (confidence) {
        confidenceDetail.textContent = `Confidence: ${(confidence * 100).toFixed(1)}%`
    }

    // Evasion Alert
    const evasionAlert = document.getElementById('evasionAlert')
    const evasionText = document.getElementById('evasionText')
    
    if (data.evasion_score && parseFloat(data.evasion_score) > 0.5) {
        evasionAlert.classList.remove('hidden')
        evasionText.textContent = `Evasion score: ${(parseFloat(data.evasion_score) * 100).toFixed(1)}% - Suspicious evasion techniques detected`
    } else {
        evasionAlert.classList.add('hidden')
    }

    // Details
    document.getElementById('resultUrl').textContent = data.url
    document.getElementById('resultDomain').textContent = data.domain || 'N/A'
    
    // Explanation
    const explanationText = document.getElementById('explanationText')
    const explanationSection = document.getElementById('explanationSection')
    
    if (data.explanation && (typeof data.explanation === 'string' || data.explanation.explanation)) {
        explanationText.textContent = typeof data.explanation === 'string' 
            ? data.explanation 
            : data.explanation.explanation
        explanationSection.classList.remove('hidden')
    } else {
        explanationSection.classList.add('hidden')
    }

    // Show results
    document.getElementById('results').classList.remove('hidden')
}

function showError(message) {
    const errorState = document.getElementById('errorState')
    const errorMessage = document.getElementById('errorMessage')
    errorMessage.textContent = message
    errorState.classList.remove('hidden')
}

