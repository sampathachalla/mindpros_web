import { Suspense, useEffect, useMemo, useRef, useState } from 'react'
import { useGLTF, useTexture } from '@react-three/drei'
import { Canvas, useFrame, useThree } from '@react-three/fiber'
import { useInView, useReducedMotion } from 'motion/react'
import { AdditiveBlending, Box3, CanvasTexture, MirroredRepeatWrapping, SRGBColorSpace } from 'three'
import pcbSurfaceUrl from '../../../../assets/hero/pcb.webp'

const modelFolder = `${import.meta.env.BASE_URL}models/`

// The PCB photo is the floor of the scene. Mirrored repeats extend the
// circuitry past the photo so the surface fills the panel at any aspect ratio.
//
// The photo was shot at an angle, so its pads are already foreshortened
// vertically (its central chip is 870px wide but only 600px tall). Laid flat
// and viewed by the camera it would be squashed a second time while the 3D
// chips are squashed once, so they'd look tilted against their pads.
// Stretching the depth by that ratio puts the photo in the chips' perspective.
const photoForeshortening = 815 / 540
const surfaceWidth = 15.4
const surfaceDepth = surfaceWidth * (1350 / 2400) * photoForeshortening
// Enough mirrored tiles to fill the whole hero when the board is the full background.
const surfaceTiles = 5

// Footprint centres measured in the photo (fractions of width / height).
// They aren't symmetric: the photo has its own perspective, so the nearer
// (bottom) clusters sit wider apart than the far (top) ones.
const photoCenter = { u: 0.499, v: 0.503 }
const padSites = {
  Govern: { u: 0.213, v: 0.226 },
  Build: { u: 0.7875, v: 0.226 },
  Operate: { u: 0.202, v: 0.794 },
  Talent: { u: 0.81, v: 0.794 },
  MindPros: photoCenter,
}

function padPosition(name) {
  const site = padSites[name]
  return {
    x: (site.u - photoCenter.u) * surfaceWidth,
    z: (site.v - photoCenter.v) * surfaceDepth,
  }
}

// Shift the photo so its central processor sits exactly at the origin.
const surfaceShiftX = (0.5 - photoCenter.u) * surfaceWidth
const surfaceShiftZ = (0.5 - photoCenter.v) * surfaceDepth

// Multiplies the photo: about 60–70% brightness with a slight blue bias.
const surfaceTint = [0.4, 0.44, 0.53]

function prepareSurface(texture) {
  texture.colorSpace = SRGBColorSpace
  texture.wrapS = MirroredRepeatWrapping
  texture.wrapT = MirroredRepeatWrapping
  texture.repeat.set(surfaceTiles, surfaceTiles)
  texture.offset.set(-(surfaceTiles - 1) / 2, -(surfaceTiles - 1) / 2)
  texture.anisotropy = 8
  texture.needsUpdate = true
}

function PcbSurface({ ref }) {
  const texture = useTexture(pcbSurfaceUrl, prepareSurface)
  return (
    <mesh ref={ref} rotation-x={-Math.PI / 2} position={[surfaceShiftX, seatHeight, surfaceShiftZ]} renderOrder={0}>
      <planeGeometry args={[surfaceWidth * surfaceTiles, surfaceDepth * surfaceTiles]} />
      {/* Tinted down (cool) so the board reads as a background, not the subject. */}
      <meshBasicMaterial map={texture} color={surfaceTint} toneMapped={false} />
    </mesh>
  )
}

// Soft square shadow (seen as a diamond under the 45°-turned chips).
let shadowTexture = null
function getShadowTexture() {
  if (shadowTexture) return shadowTexture
  const size = 128
  const canvas = document.createElement('canvas')
  canvas.width = size
  canvas.height = size
  const context = canvas.getContext('2d')
  const gradient = context.createRadialGradient(size / 2, size / 2, size * 0.18, size / 2, size / 2, size / 2)
  gradient.addColorStop(0, 'rgba(0,0,0,1)')
  gradient.addColorStop(1, 'rgba(0,0,0,0)')
  context.fillStyle = gradient
  context.fillRect(0, 0, size, size)
  shadowTexture = new CanvasTexture(canvas)
  return shadowTexture
}

// Soft additive cyan glow used for traveling power pulses and powered IC halos.
let glowTexture = null
function getGlowTexture() {
  if (glowTexture) return glowTexture
  const size = 128
  const canvas = document.createElement('canvas')
  canvas.width = size
  canvas.height = size
  const ctx = canvas.getContext('2d')
  const gradient = ctx.createRadialGradient(size / 2, size / 2, 0, size / 2, size / 2, size / 2)
  gradient.addColorStop(0, 'rgba(235, 250, 255, 1)')
  gradient.addColorStop(0.28, 'rgba(56, 189, 248, 0.85)')
  gradient.addColorStop(0.62, 'rgba(14, 165, 233, 0.25)')
  gradient.addColorStop(1, 'rgba(14, 165, 233, 0)')
  ctx.fillStyle = gradient
  ctx.fillRect(0, 0, size, size)
  glowTexture = new CanvasTexture(canvas)
  return glowTexture
}

// Glowing power bus ribbon: bright cyan-white core with soft lateral falloff.
let beamTexture = null
function getBeamTexture() {
  if (beamTexture) return beamTexture
  const width = 64
  const height = 128
  const canvas = document.createElement('canvas')
  canvas.width = width
  canvas.height = height
  const ctx = canvas.getContext('2d')
  const across = ctx.createLinearGradient(0, 0, width, 0)
  across.addColorStop(0, 'rgba(56, 189, 248, 0)')
  across.addColorStop(0.32, 'rgba(56, 189, 248, 0.45)')
  across.addColorStop(0.5, 'rgba(230, 248, 255, 1)')
  across.addColorStop(0.68, 'rgba(56, 189, 248, 0.45)')
  across.addColorStop(1, 'rgba(56, 189, 248, 0)')
  ctx.fillStyle = across
  ctx.fillRect(0, 0, width, height)
  // Softly taper the ends so the trace blends smoothly into the chips.
  ctx.globalCompositeOperation = 'destination-in'
  const along = ctx.createLinearGradient(0, 0, 0, height)
  along.addColorStop(0, 'rgba(255,255,255,0)')
  along.addColorStop(0.12, 'rgba(255,255,255,1)')
  along.addColorStop(0.88, 'rgba(255,255,255,1)')
  along.addColorStop(1, 'rgba(255,255,255,0)')
  ctx.fillStyle = along
  ctx.fillRect(0, 0, width, height)
  beamTexture = new CanvasTexture(canvas)
  return beamTexture
}

const packages = [
  { name: 'Govern', subtitle: 'Programs', ...padPosition('Govern'), scale: 0.39 },
  { name: 'Build', subtitle: 'Products', ...padPosition('Build'), scale: 0.39 },
  { name: 'Operate', subtitle: 'Platforms', ...padPosition('Operate'), scale: 0.39 },
  { name: 'Talent', subtitle: 'People', ...padPosition('Talent'), scale: 0.39 },
  { name: 'MindPROS', kicker: 'One accountable partner', x: 0, z: 0, scale: 0.43 },
]

const seatHeight = 0.2025
const lift = 2.8
const insertionTime = 0.65
const firstInsertion = 0.35
const stagger = 0.45
const settleTime = 0.45
const ringTime = 0.75
const landTimes = packages.map((_, index) => firstInsertion + index * stagger + insertionTime)
const coreIndex = packages.length - 1
const coreLand = landTimes[coreIndex]
// Once the main chip seats, a smooth optical pulse glides outward to wake all 4 ICs.
const powerTravelTime = 0.85
const powerArrive = coreLand + powerTravelTime
const powerFlashTime = 0.9
const assemblyTime = powerArrive + powerFlashTime

// Precomputed trace paths from the center chip edge to each satellite IC.
const powerTraces = packages.slice(0, coreIndex).map(({ name, x, z }) => {
  const fullDist = Math.hypot(x, z)
  const startOffset = 1.25
  const endOffset = 0.85
  return {
    name,
    angle: Math.atan2(x, z),
    startOffset,
    length: Math.max(0.2, fullDist - startOffset - endOffset),
  }
})

// Loop: hold the finished powered board, lift the parts off (last in, first out),
// pause, then assemble again.
const holdTime = 3.2
const exitTime = 0.8
const exitStagger = 0.08
const gapTime = 0.5
const exitStart = assemblyTime + holdTime
const exitEnd = exitStart + exitTime + exitStagger * (packages.length - 1)
const cycleTime = exitEnd + gapTime

// The board answers the loop: as the parts lift off it sinks away (slides
// down on screen, opposite the parts) and dims; it settles back into place
// before the next part lands.
const releaseDrop = 0.9
const releaseDim = 0.72

function boardRelease(time, repeat) {
  if (time >= exitStart) return easeInOutSine(clamp01((time - exitStart) / (exitEnd - exitStart)))
  if (repeat && time < landTimes[0]) return 1 - easeOutCubic(time / landTimes[0])
  return 0
}

// Hover: a seated part rises off the board.
const hoverHeight = 0.45
const hoverRate = 12

const cameraTargetY = 0.65

// Camera: an establishing shot (wider, turned) that eases into the final
// framing on the first assembly only, then holds still for every repeat.
const cameraRadius = 9
const cameraHeight = 11 + cameraTargetY
const orbitStart = 0.32
const zoomStart = 0.84

// Scroll parallax: the PCB (background) trails the page while the chips
// (subject) scroll with it, so the board reads as deeper. Share of the
// scrolled distance the board lags by, capped in pixels. Smaller when the
// panel is stacked on narrow screens.
const depthLag = 0.3
const depthLagNarrow = 0.15
const maxLagPx = 220
// How much a step along the ground shows up as vertical travel on screen.
const groundToScreen = (cameraHeight - cameraTargetY) / Math.hypot(cameraRadius, cameraHeight - cameraTargetY)

function clamp01(value) {
  return Math.max(0, Math.min(1, value))
}

function easeOutCubic(t) {
  return 1 - (1 - t) ** 3
}

function easeInOutSine(t) {
  return -(Math.cos(Math.PI * t) - 1) / 2
}

// The chip model's top face ("Chip Top Navy") ships as a pale grey-teal.
// Give this copy a blue top that matches the package, so it reads as one part.
const chipTopBlue = [0.03, 0.17, 0.44]

function recolorChipTop(model) {
  model.traverse((object) => {
    if (!object.isMesh || object.material?.name !== 'Chip Top Navy') return
    object.material = object.material.clone()
    object.material.color.setRGB(...chipTopBlue)
  })
  return model
}

function cloneModel({ scene }) {
  const model = scene.clone()
  const lights = []
  model.traverse((object) => {
    if (object.isLight) lights.push(object)
  })
  lights.forEach((light) => light.removeFromParent())
  return model
}

// Clone materials on a chip so emissive power-up glow can be animated per IC without mutating shared GLTF materials.
function prepareEmissive(model) {
  const emissives = []
  model.traverse((object) => {
    if (!object.isMesh || !object.material) return
    const list = Array.isArray(object.material) ? object.material : [object.material]
    const cloned = list.map((mat) => {
      const next = mat.clone()
      if (next.emissive) {
        next.emissive.set('#0f5ec9')
        next.emissiveIntensity = 0
        emissives.push(next)
      }
      return next
    })
    object.material = Array.isArray(object.material) ? cloned : cloned[0]
  })
  return emissives
}

// Dimensions of a model's top face at its rendered scale, so etched markings sit flush on it.
function chipMetrics(model, scale) {
  model.updateWorldMatrix(true, true)
  const box = new Box3().setFromObject(model)
  return {
    top: box.max.y * scale,
    span: Math.min(box.max.x - box.min.x, box.max.z - box.min.z) * scale,
  }
}

const APPLE_SANS = '-apple-system, BlinkMacSystemFont, "SF Pro Display", "Inter", "Segoe UI", sans-serif'

// Laser-etched Apple-silicon marking rendered onto a high-DPI canvas texture
// so the typography lies in true 3D perspective on each chip's top face.
function drawChipMarking(canvas, { name, subtitle, kicker, core }) {
  const size = canvas.width
  const ctx = canvas.getContext('2d')
  ctx.clearRect(0, 0, size, size)
  ctx.textAlign = 'center'
  ctx.textBaseline = 'middle'

  // Two-pass backlit draw: dark contact shadow for separation, then luminous cyan-white glow + crisp fill.
  const drawText = (text, y, font, tracking, fill, glow) => {
    ctx.font = font
    ctx.letterSpacing = tracking

    ctx.shadowColor = 'rgba(2, 10, 30, 0.85)'
    ctx.shadowBlur = 8
    ctx.shadowOffsetY = 3
    ctx.fillStyle = fill
    ctx.fillText(text, size / 2, y)

    ctx.shadowColor = glow
    ctx.shadowBlur = 18
    ctx.shadowOffsetY = 0
    ctx.fillStyle = fill
    ctx.fillText(text, size / 2, y)
  }

  if (core && kicker) {
    const words = kicker.toUpperCase().split(' ')
    const topLine = words.slice(0, -1).join(' ')
    const bottomLine = words[words.length - 1]

    drawText(topLine, size * 0.425, `700 74px ${APPLE_SANS}`, '9px', '#bae6fd', 'rgba(56, 189, 248, 0.55)')
    drawText(bottomLine, size * 0.565, `800 154px ${APPLE_SANS}`, '6px', '#ffffff', 'rgba(186, 230, 253, 0.65)')
    return
  }

  drawText(
    name,
    subtitle ? size * 0.445 : size * 0.5,
    `800 216px ${APPLE_SANS}`,
    '-4px',
    '#ffffff',
    'rgba(186, 230, 253, 0.65)',
  )

  if (subtitle) {
    drawText(subtitle, size * 0.615, `700 106px ${APPLE_SANS}`, '3px', '#bae6fd', 'rgba(56, 189, 248, 0.5)')
  }
}

function createMarkingTexture(spec) {
  const canvas = document.createElement('canvas')
  canvas.width = 1024
  canvas.height = 1024
  drawChipMarking(canvas, spec)
  const texture = new CanvasTexture(canvas)
  texture.colorSpace = SRGBColorSpace
  texture.anisotropy = 8
  texture.needsUpdate = true
  return { canvas, texture, spec }
}

function Assembly({ reducedMotion, visible, wide, panel }) {
  const [ic, chip] = useGLTF([
    `${modelFolder}ic-reference-style.glb`,
    `${modelFolder}chip-reference-style.glb`,
  ])
  const parts = useRef([])
  const rings = useRef([])
  const shadows = useRef([])
  const labels = useRef([])
  const powerBeams = useRef([])
  const powerPulses = useRef([])
  const icGlows = useRef([])
  const hovered = useRef(-1)
  const hoverLift = useRef(packages.map(() => 0))
  const shadowMap = useMemo(() => getShadowTexture(), [])
  const glowMap = useMemo(() => getGlowTexture(), [])
  const beamMap = useMemo(() => getBeamTexture(), [])
  const clock = useRef(0)
  const cycles = useRef(0)
  // Frame the full insertion path with room around the board on narrow panels.
  // On wide screens the canvas spans the whole hero but the board is framed
  // in the right-hand share of it, so frame against that width.
  const zoom = useThree(({ size }) => Math.min((wide ? size.width * rightShare : size.width) / 17.5, size.height / 10))
  const canvasWidth = useThree(({ size }) => size.width)
  const stage = useRef(null)
  const surface = useRef(null)
  const invalidate = useThree((state) => state.invalidate)
  const { models, emissives } = useMemo(() => {
    const builtModels = packages.map(({ x, z }) => (x === 0 && z === 0 ? recolorChipTop(cloneModel(chip)) : cloneModel(ic)))
    const builtEmissives = builtModels.map((model, index) => (index === coreIndex ? [] : prepareEmissive(model)))
    return { models: builtModels, emissives: builtEmissives }
  }, [chip, ic])
  const metrics = useMemo(() => models.map((model, index) => chipMetrics(model, packages[index].scale)), [models])
  const markings = useMemo(
    () => packages.map((pkg) => createMarkingTexture({ ...pkg, core: pkg.x === 0 && pkg.z === 0 })),
    [],
  )

  useEffect(() => {
    let cancelled = false
    document.fonts?.ready.then(() => {
      if (cancelled) return
      markings.forEach(({ canvas, texture, spec }) => {
        drawChipMarking(canvas, spec)
        texture.needsUpdate = true
      })
      invalidate()
    })
    return () => {
      cancelled = true
      markings.forEach(({ texture }) => texture.dispose())
    }
  }, [markings, invalidate])

  useEffect(() => {
    return () => {
      emissives.forEach((group) => group.forEach((mat) => mat.dispose()))
    }
  }, [emissives])

  useEffect(() => {
    invalidate()
  }, [visible, wide, invalidate])

  useFrame(({ camera }, delta) => {
    const step = Math.min(delta, 0.05)
    // Pointer over any chip pauses the sequence (hover lift still eases).
    if (!reducedMotion && visible && hovered.current === -1) {
      clock.current += step
      if (clock.current >= cycleTime) {
        clock.current = 0
        cycles.current += 1
      }
    }
    const time = reducedMotion ? assemblyTime : clock.current

    // Camera move on the first assembly: wide and turned -> square and closer.
    const shot = reducedMotion || cycles.current > 0 ? 1 : easeOutCubic(clamp01(time / assemblyTime))
    const angle = (1 - shot) * orbitStart
    camera.position.set(Math.sin(angle) * cameraRadius, cameraHeight, Math.cos(angle) * cameraRadius)
    camera.lookAt(0, cameraTargetY, 0)
    const nextZoom = zoom * (zoomStart + (1 - zoomStart) * shot)
    if (camera.zoom !== nextZoom) {
      camera.zoom = nextZoom
      camera.updateProjectionMatrix()
    }
    // Keep the board centred in the right-hand share of a full-width canvas,
    // using the current zoom so it stays put through the camera move.
    if (stage.current) stage.current.position.x = wide ? (canvasWidth * (1 - rightShare) / 2) / camera.zoom : 0

    // Background parallax. Runs inside the render loop, which only ticks while
    // the hero is on screen, so there is no scroll listener to throttle or clean up.
    if (surface.current && panel.current) {
      let lagPx = 0
      if (!reducedMotion) {
        const rect = panel.current.getBoundingClientRect()
        const scrolled = Math.min(Math.max(-rect.top, 0), rect.height)
        lagPx = Math.min(scrolled * (wide ? depthLag : depthLagNarrow), maxLagPx)
      }
      const release = reducedMotion ? 0 : boardRelease(time, cycles.current > 0)
      // Slide the board toward the camera along the ground: it moves down on
      // screen without changing height, so the seated chips never clip into it.
      const ground = lagPx / (camera.zoom * groundToScreen) + release * releaseDrop
      surface.current.position.x = surfaceShiftX + Math.sin(angle) * ground
      surface.current.position.z = surfaceShiftZ + Math.cos(angle) * ground
      const light = 1 - (1 - releaseDim) * release
      surface.current.material.color.setRGB(surfaceTint[0] * light, surfaceTint[1] * light, surfaceTint[2] * light)
    }

    const hoverEase = 1 - Math.exp(-step * hoverRate)

    // Smooth optical power flow from the main chip once it lands, fading out softly on exit.
    const coreLeave = clamp01((time - exitStart) / exitTime)
    const powerFadeOut = 1 - easeInOutSine(clamp01(coreLeave * 2.2))
    const travel = clamp01((time - coreLand) / powerTravelTime)
    const travelEased = easeInOutSine(travel)
    const arrive = clamp01((time - powerArrive) / powerFlashTime)
    const powerOn = easeOutCubic(arrive) * powerFadeOut
    const wavePeak = travel > 0 && travel < 1 ? Math.sin(Math.PI * travel) : 0
    const steadyBreath = !reducedMotion && arrive >= 1 && powerFadeOut > 0
      ? 0.5 + 0.5 * Math.sin((time - powerArrive) * 2.2)
      : 0.5

    // Slim, silky optical trace sheen + gliding light bead from main chip -> ICs.
    powerTraces.forEach((trace, index) => {
      const beam = powerBeams.current[index]
      if (beam) {
        const beamOpacity = travel > 0
          ? (0.14 + 0.22 * wavePeak + 0.05 * steadyBreath * powerOn) * powerFadeOut
          : 0
        const currentLen = trace.length * travelEased
        beam.visible = beamOpacity > 0.004 && currentLen > 0.01
        beam.scale.set(1, currentLen, 1)
        beam.position.z = trace.startOffset + currentLen / 2
        beam.material.opacity = beamOpacity
      }

      const pulse = powerPulses.current[index]
      if (pulse) {
        const active = travel > 0 && travel < 1 && powerFadeOut > 0
        pulse.visible = active
        if (active) {
          pulse.position.z = trace.startOffset + trace.length * travelEased
          const pulseScale = 0.75 + 0.25 * wavePeak
          pulse.scale.set(pulseScale, pulseScale, 1)
          pulse.material.opacity = wavePeak * 0.72 * powerFadeOut
        }
      }
    })

    parts.current.forEach((part, index) => {
      if (!part) return
      const isCore = index === coreIndex
      const start = firstInsertion + index * stagger
      const land = landTimes[index]
      const drop = clamp01((time - start) / insertionTime)
      const settle = clamp01((time - land) / settleTime)
      // Last part in leaves first.
      const leave = clamp01((time - exitStart - (packages.length - 1 - index) * exitStagger) / exitTime)

      // Hover lift, only for a seated part that isn't leaving.
      const canHover = !reducedMotion && settle >= 1 && leave === 0
      const target = canHover && hovered.current === index ? hoverHeight : 0
      hoverLift.current[index] += (target - hoverLift.current[index]) * hoverEase
      const raised = hoverLift.current[index]

      // Hidden until its turn; falls with gravity, then rises away on exit.
      part.visible = time > start && leave < 1
      const fall = 1 - drop * drop
      // Impact: a quick squash, then one small hop.
      const squash = settle > 0 && settle < 0.35 ? Math.sin((Math.PI * settle) / 0.35) * 0.08 : 0
      const hop = settle >= 0.35 && settle < 1 ? Math.sin((Math.PI * (settle - 0.35)) / 0.65) * 0.06 : 0
      part.position.y = seatHeight + lift * fall + hop + lift * leave * leave + raised
      part.scale.set(1 + squash * 0.5, 1 - squash, 1 + squash * 0.5)

      // Contact shadow: wide and faint while high, tight and dark once seated.
      const shadow = shadows.current[index]
      if (shadow) {
        shadow.visible = part.visible
        const near = drop * drop * (1 - leave)
        const spread = 1.6 - 0.6 * near + raised * 0.6
        shadow.scale.set(spread, spread, 1)
        shadow.material.opacity = 0.62 * near * (1 - raised * 0.9)
      }

      // Soft landing ripple ring.
      const ring = rings.current[index]
      if (ring) {
        const spread = clamp01((time - land) / ringTime)
        ring.visible = spread > 0 && spread < 1
        const size = (isCore ? 1.35 : 1) * (0.6 + 1.5 * easeOutCubic(spread))
        ring.scale.set(size, size, size)
        ring.material.opacity = 0.55 * (1 - spread)
      }

      // Smooth Apple-style IC wake-up: keep the chip body rich dark navy, add a whisper of
      // deep sapphire sheen, and gently warm the under-glow.
      if (!isCore) {
        const subtleBodySheen = powerOn * (0.035 + 0.015 * steadyBreath)
        emissives[index].forEach((mat) => {
          mat.emissiveIntensity = subtleBodySheen
        })

        const halo = icGlows.current[index]
        if (halo) {
          const haloOpacity = powerOn * (0.22 + 0.05 * steadyBreath)
          halo.visible = haloOpacity > 0.004
          const haloScale = 1 + raised * 0.15
          halo.scale.set(haloScale, haloScale, 1)
          halo.material.opacity = haloOpacity
        }
      }

      // Etched marking: ICs wake smoothly from legible standby (0.55) to full radiant brightness (1.0).
      const label = labels.current[index]
      if (label) {
        const seated = clamp01((time - land - 0.05) / 0.35) * (1 - clamp01(leave * 3))
        const brightness = isCore ? 1 : 0.55 + 0.45 * powerOn
        const shown = seated * brightness
        label.visible = shown > 0.001
        label.material.opacity = shown
      }
    })
  })

  return (
    <>
      <hemisphereLight args={['#eef6ff', '#667891', 1.6]} />
      <directionalLight position={[-4, 8, 5]} intensity={2.1} />
      <group ref={stage}>
        <PcbSurface ref={surface} />
        {packages.map(({ name, x, z }, index) => {
          const footprint = x === 0 && z === 0 ? 4.4 : 2.5
          return (
            <mesh
              key={`${name}-shadow`}
              ref={(shadow) => { shadows.current[index] = shadow }}
              position={[x, seatHeight + 0.005, z]}
              rotation={[-Math.PI / 2, 0, Math.PI / 4]}
              visible={reducedMotion}
              renderOrder={1}
            >
              <planeGeometry args={[footprint, footprint]} />
              <meshBasicMaterial
                map={shadowMap}
                color="#000000"
                transparent
                opacity={reducedMotion ? 0.62 : 0}
                depthWrite={false}
                toneMapped={false}
              />
            </mesh>
          )
        })}
        {packages.map(({ name, x, z }, index) => (
          <mesh
            key={`${name}-ring`}
            ref={(ring) => { rings.current[index] = ring }}
            position={[x, seatHeight + 0.01, z]}
            rotation-x={-Math.PI / 2}
            visible={false}
            renderOrder={2}
          >
            <ringGeometry args={[0.55, 0.7, 48]} />
            <meshBasicMaterial
              color="#38bdf8"
              transparent
              opacity={0}
              blending={AdditiveBlending}
              depthWrite={false}
              toneMapped={false}
            />
          </mesh>
        ))}
        {/* Slim optical power traces + gliding light beads from main chip to all 4 ICs. */}
        {powerTraces.map((trace, index) => (
          <group key={`${trace.name}-power`} rotation={[0, trace.angle, 0]}>
            <mesh
              ref={(beam) => { powerBeams.current[index] = beam }}
              position={[0, seatHeight + 0.012, trace.startOffset + trace.length / 2]}
              rotation-x={-Math.PI / 2}
              visible={reducedMotion}
              renderOrder={2}
            >
              <planeGeometry args={[0.18, 1]} />
              <meshBasicMaterial
                map={beamMap}
                color="#bae6fd"
                transparent
                opacity={reducedMotion ? 0.16 : 0}
                blending={AdditiveBlending}
                depthWrite={false}
                toneMapped={false}
              />
            </mesh>
            <mesh
              ref={(pulse) => { powerPulses.current[index] = pulse }}
              position={[0, seatHeight + 0.02, trace.startOffset]}
              rotation-x={-Math.PI / 2}
              visible={false}
              renderOrder={3}
            >
              <planeGeometry args={[0.58, 0.58]} />
              <meshBasicMaterial
                map={glowMap}
                color="#e0f7ff"
                transparent
                opacity={0}
                blending={AdditiveBlending}
                depthWrite={false}
                toneMapped={false}
              />
            </mesh>
          </group>
        ))}
        {/* Subtle ambient sapphire under-glow around each satellite IC once powered. */}
        {packages.slice(0, coreIndex).map(({ name, x, z }, index) => (
          <mesh
            key={`${name}-glow`}
            ref={(halo) => { icGlows.current[index] = halo }}
            position={[x, seatHeight + 0.014, z]}
            rotation={[-Math.PI / 2, 0, Math.PI / 4]}
            visible={reducedMotion}
            renderOrder={2}
          >
            <planeGeometry args={[2.9, 2.9]} />
            <meshBasicMaterial
              map={glowMap}
              color="#1d8cf8"
              transparent
              opacity={reducedMotion ? 0.22 : 0}
              blending={AdditiveBlending}
              depthWrite={false}
              toneMapped={false}
            />
          </mesh>
        ))}
        {packages.map(({ name, x, z, scale }, index) => {
          const core = x === 0 && z === 0
          return (
            <group
              key={name}
              ref={(part) => { parts.current[index] = part }}
              position={[x, seatHeight + (reducedMotion ? 0 : lift), z]}
              visible={reducedMotion}
              onPointerOver={(event) => {
                event.stopPropagation()
                hovered.current = index
              }}
              onPointerOut={() => {
                if (hovered.current === index) hovered.current = -1
              }}
            >
              <primitive object={models[index]} scale={scale} rotation-y={Math.PI / 4} />
              {/* Etched marking lies flush on the chip's top face in true 3D perspective. */}
              <mesh
                ref={(label) => { labels.current[index] = label }}
                position={[0, metrics[index].top + 0.006, 0]}
                rotation={[-Math.PI / 2, 0, 0]}
                visible={reducedMotion}
                renderOrder={3}
              >
                <planeGeometry args={[metrics[index].span * (core ? 0.74 : 0.78), metrics[index].span * (core ? 0.74 : 0.78)]} />
                <meshBasicMaterial
                  map={markings[index].texture}
                  color={[1.18, 1.22, 1.28]}
                  transparent
                  opacity={reducedMotion ? 1 : 0}
                  depthWrite={false}
                  polygonOffset
                  polygonOffsetFactor={-2}
                  toneMapped={false}
                />
              </mesh>
            </group>
          )
        })}
      </group>
    </>
  )
}
const WIDE_QUERY = '(min-width: 1024px)'
// Share of the hero width the board occupies on wide screens (matches the
// two equal columns in Hero.jsx).
const rightShare = 0.5

function useWide() {
  const [wide, setWide] = useState(() => typeof window !== 'undefined' && window.matchMedia(WIDE_QUERY).matches)
  useEffect(() => {
    const media = window.matchMedia(WIDE_QUERY)
    const sync = () => setWide(media.matches)
    sync()
    media.addEventListener('change', sync)
    return () => media.removeEventListener('change', sync)
  }, [])
  return wide
}

export default function HeroBoard() {
  const reducedMotion = useReducedMotion()
  const panel = useRef(null)
  const visible = useInView(panel)
  const wide = useWide()

  return (
    <div
      ref={panel}
      className="hero-box-right relative aspect-[3/2] min-w-0 overflow-hidden bg-[radial-gradient(ellipse_at_center,#132f50,#081429_72%)] sm:aspect-[2/1] lg:absolute lg:inset-0 lg:aspect-auto"
      role="img"
      aria-label="Govern, Build, Operate, and Talent ICs seat into a circuit board around the central MindPros chip."
    >
      <div className="absolute inset-0" aria-hidden="true">
        <Canvas
          orthographic
          camera={{ position: [0, 11 + cameraTargetY, 9], near: 0.1, far: 50 }}
          onCreated={({ camera }) => camera.lookAt(0, cameraTargetY, 0)}
          dpr={[1, 1.5]}
          frameloop={visible && !reducedMotion ? 'always' : 'demand'}
          fallback={<div className="grid h-full place-items-center text-sm text-slate-200">MindPros · Govern · Build · Operate · Talent</div>}
        >
          <Suspense fallback={null}>
            <Assembly
              key={reducedMotion ? 'static' : 'animated'}
              reducedMotion={reducedMotion}
              visible={visible}
              wide={wide}
              panel={panel}
            />
          </Suspense>
        </Canvas>
      </div>
      {/* Vignette: darkens the edges so the eye settles on the center chip. */}
      <div
        className="pointer-events-none absolute inset-0 bg-[radial-gradient(ellipse_at_center,transparent_35%,rgb(4_12_32/0.65)_75%,rgb(4_12_32/0.92)_100%)] lg:bg-[radial-gradient(ellipse_at_75%_50%,transparent_22%,rgb(4_12_32/0.62)_55%,rgb(4_12_32/0.92)_100%)]"
        aria-hidden="true"
      />
    </div>
  )
}
