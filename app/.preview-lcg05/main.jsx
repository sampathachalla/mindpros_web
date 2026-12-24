// Preview-only entry: the LCG05 group from the real site code, for the
// owner's private review page. Not part of the website build.
import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import '../src/index.css'
import '../src/styles/cinematic.css'
import LenisProvider from '../src/core/scrolling/LenisProvider'
import LCG05Products from '../src/experiences/LCG05-Products'

document.documentElement.classList.add('mp-cinematic')

createRoot(document.getElementById('root')).render(
  <StrictMode>
    <LenisProvider>
      <LCG05Products />
    </LenisProvider>
  </StrictMode>,
)
