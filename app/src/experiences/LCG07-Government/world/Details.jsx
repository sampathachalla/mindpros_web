// LCG07 · what makes the district a real place: rooftop equipment, street lamps
// and trees. Shapes from Sculta and Blender (make_details.py,
// build_detail.py, build_buildings.py); details.json says where each one stands.
import { useLayoutEffect, useRef } from 'react'
import details from '../story/details.json'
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

export default function Details() {
  return (
    <>
      {Object.keys(KINDS).map((kind) => <Standing key={kind} kind={kind} />)}
    </>
  )
}
