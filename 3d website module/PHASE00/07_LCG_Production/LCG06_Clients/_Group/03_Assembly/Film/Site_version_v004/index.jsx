// LCG06 · Clients: The Living Network. One way down: the tie of the MindPROS logo,
// the company figures, three delivery environments, then the clients on glass
// cards around a metal column, sector by sector, and at the end the map with all
// of them connected. Draft pictures. The way in through the router port follows.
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
