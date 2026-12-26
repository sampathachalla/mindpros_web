// LCG09 · Connectivity: The Communication Keyboard. The whole group in story
// order; C05 before C02 is intended. The last scene belongs to the form.
import ConnectivityStage from './ConnectivityStage'
import * as Introduction from './components/P09-C01-ContactIntroduction'
import * as Presence from './components/P09-C05-GlobalPresence'
import * as Channels from './components/P09-C02-ContactChannels'
import * as Guidance from './components/P09-C03-InquiryGuidance'
import * as ContactForm from './components/P09-C04-ContactForm'
import * as Enter from './transitions/TR_LCG08_to_LCG09'

const SCENES = [Enter, Introduction, Presence, Channels, Guidance, ContactForm]

export default function LCG09Connectivity() {
  return (
    <section id="LCG09" data-lcg-id="LCG09" aria-label="Contact MindPROS">
      <ConnectivityStage scenes={SCENES} />
    </section>
  )
}
