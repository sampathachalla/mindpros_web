// LCG07 · what makes the district a real place: rooftop equipment, street lamps,
// trees and moving cars. Shapes from Sculta and Blender (make_details.py,
// build_detail.py, build_buildings.py); details.json says where each one stands.
import { useLayoutEffect, useRef } from 'react'
import { useFrame } from '@react-three/fiber'
import details from '../story/details.json'
import { clock, CUT } from '../story/clock'
import { Copies } from './models'

// The parts one thing is made of: [name in world.glb, surface].
// eslint-disable-next-line react/only-export-components
export const KINDS = {
  unit: [['d_unit_steel', 'steel'], ['d_unit_graphite', 'graphite']],
  vent: [['d_vent_steel', 'steel']],
  tank: [['d_tank_steel', 'steel'], ['d_tank_graphite', 'graphite']],
  mast: [['d_mast_steel', 'steel']],
  house: [['d_house_stone', 'stone'], ['d_house_graphite', 'graphite']],
  cooler: [['d_cooler_steel', 'steel'], ['d_cooler_graphite', 'graphite']],
  skylight: [['d_skylight_steel', 'steel'], ['d_skylight_glass', 'glass']],
  entrance: [['d_entrance_steel', 'steel'], ['d_entrance_stone', 'stone'], ['d_entrance_light', 'lamp']],
  lamp: [['d_lamp_graphite', 'graphite'], ['d_lamp_light', 'lamp']],
  planter: [['d_planter_stone', 'stone']],
  tree: [['d_tree_trunk', 'bark'], ['d_tree_leaves', 'leaf']],
}
const CAR = [['d_car_paint', 'paint'], ['d_car_glass', 'glass'], ['d_car_dark', 'slab'], ['d_car_front', 'lamp'], ['d_car_rear', 'tail']]
const PAINTS = [[0.55, 0.58, 0.62], [0.03, 0.035, 0.045], [0.2, 0.22, 0.26], [0.75, 0.77, 0.8], [0.04, 0.09, 0.18], [0.09, 0.1, 0.11]]

function Standing({ kind }) {
  const copies = useRef([])
  const place = useRef(null)
  const spots = details.spots[kind]
  useLayoutEffect(() => {
    const p = place.current
    spots.forEach(([x, y, z, turn, size], i) => {
      p.position.set(x, y, z)
      p.rotation.y = turn
      p.scale.setScalar(size)
      p.updateMatrix()
      copies.current.forEach((mesh) => mesh?.setMatrixAt(i, p.matrix))
    })
    copies.current.forEach((mesh) => { if (mesh) mesh.instanceMatrix.needsUpdate = true })
  }, [spots])
  return (
    <>
      <group ref={place} visible={false} />
      {KINDS[kind].map(([name, surface], i) => (
        <Copies key={name} ref={(el) => { copies.current[i] = el }} name={name} surface={surface} count={spots.length} />
      ))}
    </>
  )
}

function Cars() {
  const copies = useRef([])
  const place = useRef(null)
  const { cars } = details
  useLayoutEffect(() => {
    const body = copies.current[0]
    const colour = body.material.color.clone()
    cars.forEach((car, i) => body.setColorAt(i, colour.setRGB(...PAINTS[Math.floor(car[6] * PAINTS.length)])))
    body.instanceColor.needsUpdate = true
  }, [cars])
  useFrame((state) => {
    if (clock.t > 18 && clock.t < CUT.table) return
    const p = place.current
    cars.forEach(([x0, z0, x1, z1, start, speed], i) => {
      const s = (start + state.clock.elapsedTime * speed) % 1
      p.position.set(x0 + (x1 - x0) * s, 0.02, z0 + (z1 - z0) * s)
      p.rotation.y = Math.atan2(x0 - x1, z0 - z1)
      p.scale.setScalar(Math.min(1, Math.min(s, 1 - s) * 30 + 0.001)) // comes and goes at the ends of its street
      p.updateMatrix()
      copies.current.forEach((mesh) => mesh?.setMatrixAt(i, p.matrix))
    })
    copies.current.forEach((mesh) => { if (mesh) mesh.instanceMatrix.needsUpdate = true })
  })
  return (
    <>
      <group ref={place} visible={false} />
      {CAR.map(([name, surface], i) => (
        <Copies key={name} ref={(el) => { copies.current[i] = el }} name={name} surface={surface} count={cars.length} castShadow={false} />
      ))}
    </>
  )
}

export default function Details() {
  return (
    <>
      {Object.keys(KINDS).map((kind) => <Standing key={kind} kind={kind} />)}
      <Cars />
    </>
  )
}
