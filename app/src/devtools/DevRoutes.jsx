// Development preview routes. Mounted by App.jsx only when import.meta.env.DEV
// is true, so nothing here ships in the production build.
//   /dev/workstation           Phase 00 master workstation
//   /dev/lcg/01/P01-C01        LCG01 Hero
//   /dev/lcg/01/P02-C01        LCG01 Company introduction
//   /dev/lcg/01/P02-C02        LCG01 Operating philosophy
//   /dev/lcg/02/P01-C02        LCG02 Connected delivery system
//   /dev/review                close-up assets approved by the owner
import { useEffect } from 'react'
import AssetReview from './review/AssetReview'
import { Route, Routes } from 'react-router-dom'
import LenisProvider from '../core/scrolling/LenisProvider'
import MasterWorkstation from '../experiences/phase00/MasterWorkstation'
import Hero from '../experiences/LCG01-Identity/components/P01-C01-Hero'
import CompanyIntroduction from '../experiences/LCG01-Identity/components/P02-C01-CompanyIntroduction'
import OperatingPhilosophy from '../experiences/LCG01-Identity/components/P02-C02-OperatingPhilosophy'
import ConnectedDeliverySystem from '../experiences/LCG02-Operations/components/P01-C02-ConnectedDeliverySystem'
import '../styles/cinematic.css'

export default function DevRoutes() {
  useEffect(() => {
    document.documentElement.classList.add('mp-cinematic')
    return () => document.documentElement.classList.remove('mp-cinematic')
  }, [])
  return (
    <LenisProvider>
      <Routes>
        <Route path="workstation" element={<MasterWorkstation />} />
        <Route path="lcg/01/P01-C01" element={<Hero />} />
        <Route path="lcg/01/P02-C01" element={<CompanyIntroduction />} />
        <Route path="lcg/01/P02-C02" element={<OperatingPhilosophy />} />
        <Route path="lcg/02/P01-C02" element={<ConnectedDeliverySystem />} />
        <Route path="review" element={<AssetReview />} />
        <Route path="*" element={<p className="p-8 font-mono text-sm text-slate-400">Unknown dev route.</p>} />
      </Routes>
    </LenisProvider>
  )
}
