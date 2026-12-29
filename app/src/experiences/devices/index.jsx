// DEVICES · LCG03 and LCG04: inside the Codex Micro and the DGX Spark. Every component has a
// folder in its group: content.js (the words), scenes/ (a file for each scene) and section.js.
import BuildScene from '../build/BuildScene'
import DevicePanel from './DevicePanel'
import { GROUPS } from './stops'
import styles from './devices.module.css'

function Section({ section: { name, scenes, cards } }) {
  const last = scenes.at(-1)
  return scenes.map((scene) => (
    <BuildScene key={scene.id} scene={scene}>
      {cards && scene === last && <DevicePanel label={`${name}, in detail`} cards={cards} />}
    </BuildScene>
  ))
}

export default function Devices() {
  return GROUPS.map(({ id, name, sections }) => (
    <div key={id} className={styles.group} role="region" aria-label={name} data-lcg-id={id}>
      {sections.map((section) => <Section key={section.id} section={section} />)}
    </div>
  ))
}
