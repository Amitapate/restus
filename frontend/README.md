# Restus Frontend

React-based frontend for the Restus Phishing Detection System.

## Tech Stack

- **React 18** - UI library
- **Vite** - Build tool
- **React Router** - Routing
- **Axios** - HTTP client
- **TanStack Query** - Data fetching
- **Tailwind CSS** - Styling

## Getting Started

### Prerequisites

- Node.js 18+ and npm/yarn

### Installation

```bash
cd frontend
npm install
```

### Development

```bash
npm run dev
```

The frontend will run on http://localhost:3000

### Build

```bash
npm run build
```

### Environment Variables

Create a `.env` file (optional):

```
VITE_API_URL=http://localhost:8000
```

## Features

- ✅ User authentication (Login/Register)
- ✅ URL analysis interface
- ✅ Real-time phishing detection results
- ✅ Risk score visualization
- ✅ Evasion detection display
- ✅ Responsive design

## Project Structure

```
frontend/
├── src/
│   ├── components/     # Reusable components
│   ├── contexts/       # React contexts (Auth)
│   ├── pages/          # Page components
│   ├── services/       # API services
│   ├── App.jsx         # Main app component
│   └── main.jsx        # Entry point
├── public/             # Static assets
└── package.json
```

