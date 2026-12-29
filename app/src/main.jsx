import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import './index.css'
import App from './compare/CompareApp.jsx' // web_ffmpeg test: only LCG01 and LCG02. The whole site: './App.jsx'

createRoot(document.getElementById('root')).render(
  <StrictMode>
    <App />
  </StrictMode>,
)
