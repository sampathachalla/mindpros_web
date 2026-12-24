// LCG07 · Government: The World Within. The whole group in its order. It starts
// and ends on the vertical monitor and leaves towards the webcam (LCG08).
import GovernmentStage from './GovernmentStage'
import * as Introduction from './components/P05-C01-GovernmentIntroduction'
import * as Contract from './components/P05-C02-FeaturedContract'
import * as Credentials from './components/P05-C03-ProcurementCredentials'
import * as Delivery from './components/P05-C04-GovernmentDeliveryProcess'
import * as Enter from './transitions/TR_LCG06_to_LCG07'
import * as Leave from './transitions/TR_LCG07_to_LCG08'

const SCENES = [Enter, Introduction, Contract, Credentials, Delivery, Leave]

export default function LCG07Government() {
  return (
    <section id="LCG07" data-lcg-id="LCG07" aria-label="Government technology services">
      <GovernmentStage scenes={SCENES} />
    </section>
  )
}
