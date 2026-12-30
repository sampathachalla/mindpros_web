// BUILD · LCG01 and LCG02: from single parts to a running computer (story.js).
import '../phase00/workstation.css' // [data-waiting] and the black cover of a jump
import BuildHeader from './BuildHeader'
import BuildPanel from './BuildPanel'
import BuildRing from './BuildRing'
import BuildScene from './BuildScene'
import { RELATIONSHIP, SCENES } from './story'
import { useSwipes } from './swipe'

// The panel after a film, by scene.
const PANELS = {
  TOGETHER: { label: 'Working relationship, in detail', ...RELATIONSHIP },
}

export default function Build() {
  useSwipes()
  return (
    <>
      <BuildHeader />
      <BuildRing />
      {SCENES.map((scene, i) => (
        <BuildScene key={scene.id} scene={scene} first={i === 0}>
          {PANELS[scene.id] && <BuildPanel {...PANELS[scene.id]} />}
        </BuildScene>
      ))}
    </>
  )
}
