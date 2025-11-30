# Restus Desktop Application

Electron-based desktop application for Restus Phishing Detection System.

## Features

- 🖥️ Native desktop experience
- 🔐 User authentication
- 🎯 URL analysis with ML models
- 📊 Visual risk score display
- ⚡ Real-time results
- 🎨 Modern, clean UI

## Prerequisites

- Node.js 18+ and npm
- Backend API running on `http://localhost:8000`

## Installation

```bash
cd desktop
npm install
```

## Development

```bash
npm start
```

This will:
1. Start Electron
2. Load the desktop application
3. Connect to the backend API

## Building

### Windows
```bash
npm run build:win
```

### macOS
```bash
npm run build:mac
```

### Linux
```bash
npm run build:linux
```

Builds will be in the `dist/` directory.

## Configuration

The app connects to the backend API at `http://localhost:8000` by default.

To change the API URL, set the environment variable:
```bash
API_URL=http://your-api-url:8000 npm start
```

## Project Structure

```
desktop/
├── main.js              # Main Electron process
├── preload.js           # Preload script (secure IPC bridge)
├── package.json         # Dependencies and build config
├── renderer/           # Frontend code
│   ├── index.html      # Main HTML
│   ├── styles.css      # Styles
│   └── renderer.js     # Frontend logic
└── assets/              # Icons and assets
```

## How It Works

1. **Electron Main Process** (`main.js`)
   - Handles window creation
   - Manages IPC communication
   - Connects to backend API

2. **Preload Script** (`preload.js`)
   - Provides secure API bridge
   - Exposes `window.electronAPI`

3. **Renderer Process** (`renderer/`)
   - UI and user interactions
   - Calls Electron API for backend communication

## API Integration

The desktop app communicates with the FastAPI backend through Electron's IPC:

- **Authentication**: Login, Register, Get User
- **URL Analysis**: Analyze URLs for phishing
- **Error Handling**: User-friendly error messages

## Security

- Context isolation enabled
- Node integration disabled in renderer
- Secure IPC bridge via preload script

## Troubleshooting

**Backend Connection Failed**
- Ensure backend is running on `http://localhost:8000`
- Check firewall settings
- Verify API URL in environment variables

**Authentication Issues**
- Make sure backend database is set up
- Check Supabase connection
- Verify user exists in database

## License

MIT

