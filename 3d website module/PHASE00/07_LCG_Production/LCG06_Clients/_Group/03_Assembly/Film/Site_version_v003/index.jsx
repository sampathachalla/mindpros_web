// LCG06 · Clients: The Living Network. The tie of the MindPROS logo stands on the
// router board; its light forms the company figures and runs on to the three
// delivery environments. Then the clients leave their places on the board and
// climb in a spiral around the logo, sector by sector; at the end
// the spiral unwinds into the map of the network, with all of them connected. Draft pictures. The way in through the port follows.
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
