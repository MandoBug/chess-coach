import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'

import { App } from './App'
import './layout.css'

createRoot(document.getElementById('page')!).render(
  <StrictMode>
    <App />
  </StrictMode>,
)
