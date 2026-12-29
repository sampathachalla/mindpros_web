// Test page of the web_ffmpeg branch: only LCG01 and LCG02, in page order, with
// a meter for the data used. main.jsx shows it in place of App.
//   /                  scroll video (AV1, or H.264 where AV1 does not play)
//   /?codec=h264       scroll video, H.264 only
//   /?media=pictures   the pictures, as on the website now
import { BrowserRouter } from 'react-router-dom'
import '../experiences/phase00/workstation.css' // hides a scene until its own scroll starts ([data-waiting])
import Follow from '../core/rendering/Follow'
import LenisProvider from '../core/scrolling/LenisProvider'
import Hero from '../experiences/LCG01-Identity/components/P01-C01-Hero'
import CompanyIntroduction from '../experiences/LCG01-Identity/components/P02-C01-CompanyIntroduction'
import OperatingPhilosophy from '../experiences/LCG01-Identity/components/P02-C02-OperatingPhilosophy'
import ConnectedDeliverySystem from '../experiences/LCG02-Operations/components/P01-C02-ConnectedDeliverySystem'
import EngagementModel from '../experiences/LCG02-Operations/components/P03-C03-EngagementModel'
import EngagementProcess from '../experiences/LCG02-Operations/components/P01-C06-EngagementProcess'
import ClientDeliveryCapabilities from '../experiences/LCG02-Operations/components/P06-C05-ClientDeliveryCapabilities'
import WorkingRelationship from '../experiences/LCG02-Operations/components/P06-C06-WorkingRelationship'
import DataMeter from './DataMeter'

const NEXT = [
  ['P02-C01', CompanyIntroduction],
  ['P02-C02', OperatingPhilosophy],
  ['P01-C02', ConnectedDeliverySystem],
  ['P03-C03', EngagementModel],
  ['P01-C06', EngagementProcess],
  ['P06-C05', ClientDeliveryCapabilities],
  ['P06-C06', WorkingRelationship],
]

export default function CompareApp() {
  return (
    <BrowserRouter basename={import.meta.env.BASE_URL}>
      <LenisProvider>
        <main id="main-content" className="min-h-screen overflow-x-clip bg-slate-950 text-slate-100">
          <Hero />
          {NEXT.map(([id, Scene]) => <Follow key={id} sceneId={id}><Scene /></Follow>)}
        </main>
        <DataMeter />
      </LenisProvider>
    </BrowserRouter>
  )
}
