// Development preview routes. Mounted by App.jsx only when import.meta.env.DEV
// is true, so nothing here ships in the production build.
//   /dev/workstation           Phase 00 master workstation
//   /dev/lcg/01/P01-C01        LCG01 Hero
//   /dev/lcg/01/P02-C01        LCG01 Company introduction
//   /dev/lcg/01/P02-C02        LCG01 Operating philosophy
//   /dev/lcg/02/P01-C02        LCG02 Connected delivery system
//   /dev/lcg/02/P03-C03        LCG02 Engagement model
//   /dev/lcg/05                LCG05 whole group in order (live SVG)
//   /dev/lcg/05/P04-C01        LCG05 Products introduction
//   /dev/lcg/05/P04-C03        LCG05 Solution categories
//   /dev/lcg/05/P04-C02        LCG05 Five Product Showcase (with P04-C04 details)
//   /dev/lcg/05/P04-C05        LCG05 AI product capabilities
//   /dev/lcg/07/P05-C01        LCG07 Government introduction (live 3D)
//   /dev/lcg/07/parts          LCG07 left monitor parts, close up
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
import EngagementModel from '../experiences/LCG02-Operations/components/P03-C03-EngagementModel'
import LCG05Products from '../experiences/LCG05-Products'
import ProductsIntroduction from '../experiences/LCG05-Products/components/P04-C01-ProductsIntroduction'
import FiveProductShowcase from '../experiences/LCG05-Products/components/P04-C02-FiveProductShowcase'
import SolutionCategories from '../experiences/LCG05-Products/components/P04-C03-SolutionCategories'
import AIProductCapabilities from '../experiences/LCG05-Products/components/P04-C05-AIProductCapabilities'
import GovernmentIntroduction from '../experiences/LCG07-Government/components/P05-C01-GovernmentIntroduction'
import LCG07PartsReview from '../experiences/LCG07-Government/PartsReview'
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
        <Route path="lcg/02/P03-C03" element={<EngagementModel />} />
        <Route path="lcg/05" element={<LCG05Products />} />
        <Route path="lcg/05/P04-C01" element={<ProductsIntroduction />} />
        <Route path="lcg/05/P04-C03" element={<SolutionCategories />} />
        <Route path="lcg/05/P04-C02" element={<FiveProductShowcase />} />
        <Route path="lcg/05/P04-C05" element={<AIProductCapabilities />} />
        <Route path="lcg/07/P05-C01" element={<GovernmentIntroduction />} />
        <Route path="lcg/07/parts" element={<LCG07PartsReview />} />
        <Route path="review" element={<AssetReview />} />
        <Route path="*" element={<p className="p-8 font-mono text-sm text-slate-400">Unknown dev route.</p>} />
      </Routes>
    </LenisProvider>
  )
}
