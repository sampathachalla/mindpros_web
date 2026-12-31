// BUILD · The desk (LCG00), then LCG01 and LCG02 in a container over it: from single parts to a running computer; then the desk again (story.js).
import '../phase00/workstation.css' // [data-waiting] and the black cover of a jump
import BuildHeader from './BuildHeader'
import BuildRing from './BuildRing'
import BuildScene from './BuildScene'
import { OPENING, RETURN, SCENES } from './story'
import { useSwipes } from './swipe'

export default function Build() {
  useSwipes()
  return (
    <>
      <BuildHeader />
      <BuildRing />
      <BuildScene scene={OPENING} first />
      {SCENES.map((scene) => <BuildScene key={scene.id} scene={scene} />)}
      <BuildScene scene={RETURN} />
    </>
  )
}
