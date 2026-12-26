// LCG06 · Clients: The Living Network. The clients leave their places
// on the router board and climb in a spiral around the M, sector by sector; then
// the spiral unwinds into the map of the network, with all of them connected. Draft pictures. The way in through the port,
// the company figures and the delivery context follow.
import ClientsStage from './ClientsStage'
import * as Introduction from './components/P06-C01-ClientsIntroduction'
import * as Industries from './components/P06-C02-IndustriesSupported'
import * as Showcase from './components/P06-C04-ClientLogoShowcase'

const SCENES = [Introduction, Industries, Showcase]

export default function LCG06Clients() {
  return (
    <section id="LCG06" data-lcg-id="LCG06" aria-label="Clients and operating environments">
      <ClientsStage scenes={SCENES} />
    </section>
  )
}
