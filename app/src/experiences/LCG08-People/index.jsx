// LCG08 · People, culture and growth: The Optical Observatory. Draft pictures
// of the way in (S00), the drawing desk (S01), the archive (S02) and the
// overview (S03). The other scenes follow; the button to the form comes with it.
import * as Introduction from './components/P08-C01-CareersIntroduction'
import * as TalentNetwork from './components/P08-C02-TalentNetworkIntroduction'
import PeopleStage from './PeopleStage'

// LCG07 already uses the id TR_LCG07_to_LCG08 for its own last scene.
const Enter = { id: 'LCG08-ENTER', name: 'Into the webcam' }
const SCENES = [Enter, Introduction, TalentNetwork]

export default function LCG08People() {
  return (
    <section id="LCG08" data-lcg-id="LCG08" aria-label="Careers at MindPROS">
      <PeopleStage scenes={SCENES} />
    </section>
  )
}
