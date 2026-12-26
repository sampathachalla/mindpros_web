// LCG06 · Clients: The Living Network. The router board is a map: the signal
// leaves the processor under the M and lights the clients sector by sector,
// until all of them are connected. Draft pictures. The way in through the port,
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
