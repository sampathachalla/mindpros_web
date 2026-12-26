// LCG06 · Clients: The World of Connectivity. Through the inside of the desk router:
// the tie on the processor, the company figures, three delivery environments, then
// four industry structures around one core, each with its clients. Grey draft
// pictures played by scroll, no 3D in the browser. The way in from the desk follows.
import ClientsStage from './ClientsStage'
import * as Introduction from './components/P06-C01-ClientsIntroduction'
import * as Statistics from './components/P02-C03-CompanyStatistics'
import * as Delivery from './components/P06-C03-DeliveryContext'
import * as Industries from './components/P06-C02-IndustriesSupported'
import * as Showcase from './components/P06-C04-ClientLogoShowcase'

const SCENES = [Introduction, Statistics, Delivery, Industries, Showcase]

export default function LCG06Clients() {
  return (
    <section id="LCG06" data-lcg-id="LCG06" aria-label="Clients and operating environments">
      <ClientsStage scenes={SCENES} />
    </section>
  )
}
