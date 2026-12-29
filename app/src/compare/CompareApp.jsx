// Test page of the web_ffmpeg branch: LCG01 and LCG02, redesigned as the building
// of a computer (experiences/build), then LCG03 and LCG04 (experiences/devices). main.jsx shows it in place of App.
//   /                  scroll video (AV1, or H.264 where AV1 does not play)
//   /?meter            the same, with a meter for the data used
//   /?codec=h264       scroll video, H.264 only, with the meter
//   /?media=pictures   the pictures instead of video, with the meter
import { BrowserRouter } from 'react-router-dom'
import LenisProvider from '../core/scrolling/LenisProvider'
import Build from '../experiences/build'
import Devices from '../experiences/devices'
import DataMeter from './DataMeter'

const METER = ['meter', 'codec', 'media'].some((name) => new URLSearchParams(window.location.search).has(name))

export default function CompareApp() {
  return (
    <BrowserRouter basename={import.meta.env.BASE_URL}>
      <LenisProvider>
        <main id="main-content" className="min-h-screen overflow-x-clip bg-black text-slate-100">
          <Build />
          <Devices />
        </main>
        {METER && <DataMeter />}
      </LenisProvider>
    </BrowserRouter>
  )
}
