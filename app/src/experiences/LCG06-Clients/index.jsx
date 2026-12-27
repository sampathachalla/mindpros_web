// LCG06 · Clients: The World of Connectivity. Through the inside of the desk router:
// the tie on the processor, the company figures, three delivery environments, then
// four industry structures around one core, each with its clients. Grey draft
// pictures played by scroll, no 3D in the browser. It begins with the desk router itself, which opens part
// by part (production: enter06.py).
import ClientsStage from './ClientsStage'
import * as Introduction from './components/P06-C01-ClientsIntroduction'
import * as Statistics from './components/P02-C03-CompanyStatistics'
import * as Delivery from './components/P06-C03-DeliveryContext'
import * as Industries from './components/P06-C02-IndustriesSupported'
import * as Showcase from './components/P06-C04-ClientLogoShowcase'

const Enter = { id: 'LCG06-ENTER', name: 'Into the router' }
const SCENES = [Enter, Introduction, Statistics, Delivery, Industries, Showcase]

export default function LCG06Clients() {
  return (
    <section id="LCG06" data-lcg-id="LCG06" aria-label="Clients and operating environments">
      <ClientsStage scenes={SCENES} />
    </section>
  )
}
