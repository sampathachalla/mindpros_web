// P05-C04 · the 3D part: operations table, plan, team and the five buildings.
import { useRef } from 'react'
import { useFrame } from '@react-three/fiber'
import { clamp, clock, CUT, mix, ss, story } from '../../story/clock'
import { During, LightPart } from '../../world/Light'
import { Part } from '../../world/models'
import { KINDS } from '../../world/Details'
import details from '../../story/details.json'

const [PX, PZ] = story.plot

function OperationsTable() {
  const table = useRef(null)
  useFrame(() => {
    if (table.current) table.current.position.y = -ss(41.2, 43.4, clock.t) * 90
  })
  return (
    <During from={CUT.table} to={43.6}>
      <group ref={table}>
        <Part name="k_table" surface="graphite" />
        <Part name="k_table_line" surface="rim" />
      </group>
    </During>
  )
}

const POSES = ['k_person', 'k_person_b', 'k_person_c']

function Team() {
  const people = useRef([])
  useFrame(() => {
    const all = clamp((clock.t - 33.8) / 2.2)
    story.team.forEach(([x, z], i) => {
      const person = people.current[i]
      if (!person) return
      const k = ss(i * 0.055, i * 0.055 + 0.5, all)
      person.visible = k > 0.001
      person.position.set(
        mix(PX + x * 1.1 - 16 - i * 1.3, PX + x, k),
        0.15 + Math.sin(k * Math.PI) * 2.4,
        mix(PZ + 11 + (i % 3) * 1.2, PZ + z, k),
      )
      person.scale.setScalar(1.15 * Math.min(1, k * 4) + 0.001)
    })
  })
  return story.team.map((spot, i) => (
    <group key={spot.join()} ref={(el) => { people.current[i] = el }} rotation-y={Math.sin(i * 2.3) * 1.1 - 0.3}>
      <Part name={POSES[i % 3]} surface="suit" />
      {i % 3 === 1 && <Part name="k_tablet" surface="glass" />}
    </group>
  ))
}

function Buildings() {
  const groups = useRef([])
  useFrame(() => {
    const rise = ss(36.2, 38.6, clock.t) * 1.05
    story.project.forEach(([, , , delay], i) => {
      const g = groups.current[i]
      if (!g) return
      const up = ss(delay, delay + 0.45, rise)
      g.visible = up > 0.004
      g.scale.y = Math.max(up, 0.001)
    })
  })
  // Lit in gold and white: this is the requirement, delivered.
  const windows = (m, t) => { m.uGain = 1.6 * ss(38.4, 39.8, t) }
  return story.project.map(([x, z], i) => (
    <group key={`${x},${z}`} ref={(el) => { groups.current[i] = el }} position={[x, 0, z]}>
      <Part name={`project_${i}`} surface="glass" />
      <Part name={`project_${i}_frames`} surface="frame" />
      <Part name="k_block" surface="graphite" position={[0, details.slabs[i][2] + 0.06, 0]} scale={[details.slabs[i][0] + 0.14, 0.18, details.slabs[i][1] + 0.14]} />
      {details.roofs.filter(([building]) => building === i).flatMap(([, kind, rx, rz, h]) => KINDS[kind].map(([name, surface]) => (
        <Part key={`${name}${rx}${rz}`} name={name} surface={surface} position={[rx, h + 0.14, rz]} />
      )))}
      <LightPart name={`project_${i}_windows`} uFlat={1} uRoom={1} uFlow={0} uGold={0.7} update={windows} />
    </group>
  ))
}

export default function Scene() {
  return (
    <During from={CUT.table} to={100}>
      <OperationsTable />
      <LightPart
        name="blueprint"
        uGold={1}
        uFlow={0}
        update={(m, t) => {
          m.uReveal = ss(31.7, 33.7, t) * 1.25
          m.uGain = 2 * (1 - 0.85 * ss(36.6, 38.4, t)) * (1 - ss(39, 40, t))
        }}
      />
      <Team />
      <LightPart
        name="team_links"
        update={(m, t) => {
          m.uReveal = ss(35, 36.2, t) - 0.001
          m.uGain = 1.8 * ss(35, 35.1, t) * (1 - ss(38, 39, t))
        }}
      />
      <Buildings />
      <During from={36} to={100}>
        <pointLight color="#ffbd6e" intensity={160} distance={30} decay={2} position={[PX - 2, 9, PZ + 12]} />
      </During>
    </During>
  )
}
