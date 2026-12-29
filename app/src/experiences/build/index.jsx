// BUILD · LCG01 and LCG02: from single parts to a running computer (story.js).
import '../phase00/workstation.css' // [data-waiting] and the black cover of a jump
import BuildHeader from './BuildHeader'
import BuildPanel from './BuildPanel'
import BuildScene from './BuildScene'
import { PHILOSOPHY, RELATIONSHIP, SCENES } from './story'

// The panel after a film, by scene.
const PANELS = {
  'P02-C02': { label: 'Operating philosophy, in detail', ...PHILOSOPHY },
  TOGETHER: { label: 'Working relationship, in detail', ...RELATIONSHIP },
}

export default function Build() {
  return (
    <>
      <BuildHeader />
      {SCENES.map((scene, i) => (
        <BuildScene key={scene.id} scene={scene} first={i === 0}>
          {PANELS[scene.id] && <BuildPanel {...PANELS[scene.id]} />}
        </BuildScene>
      ))}
    </>
  )
}
