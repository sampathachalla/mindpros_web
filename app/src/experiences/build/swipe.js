// BUILD · One swipe, one step. A swipe, a turn of the wheel or a scroll key plays the page to its
// next resting place (restsOf in story.js: every text of every scene; then the panels) and stops
// there. Quick swipes one after the other are stacked: the page runs on without stops, at double
// speed. A later swipe waits for its turn: one step, then the next (swipeMotion.js).
// With reduced motion the page is an ordinary one and scrolls as usual.
import { useEffect } from 'react'
import { subscribeFrame } from '../../core/animation/AnimationManager'
import { prefersReducedMotion } from '../../core/animation/GSAPController'
import { scrollToY } from '../../core/scrolling/LenisProvider'
import { GROUPS } from '../devices/stops'
import { startOf } from '../phase00/jump'
import { restsOf, SCENES } from './story'
import { addSwipe, advance, heldLongEnough, swipeReader } from './swipeMotion'

const ALL = [...SCENES, ...GROUPS.flatMap(({ sections }) => sections.flatMap(({ scenes }) => scenes))]

const TOUCH = 36 // px a finger moves before it is a swipe
const NEAR = 8 // px: two places this close are one
const PART = 0.8 // of the screen: one step down a panel that is taller than the screen

// Read at each step, so a new window size needs nothing.
function placesOnPage() {
  const view = window.innerHeight
  const header = document.querySelector('header')?.offsetHeight ?? 0
  const places = []
  ALL.forEach((scene) => {
    restsOf(scene).forEach((share) => places.push(startOf(scene.id, share)))
    const panel = document.getElementById(scene.id)?.children[2] // after the stage and its way (BuildScene.jsx)
    if (!panel) return
    const box = panel.getBoundingClientRect()
    const top = box.top + window.scrollY - header
    const bottom = box.bottom + window.scrollY - view - 4 // the next scene starts right after it
    for (let y = top; y < bottom - view * 0.15; y += view * PART) places.push(y)
    places.push(bottom)
  })
  const end = document.documentElement.scrollHeight - view
  return [...places.filter((y) => y < end - NEAR), end]
}

let run = null // the movement under way (swipeMotion.js)
let off = null
let before = -Infinity // when the last swipe came
let shown = 0 // where the page was put last

function stop() {
  off?.()
  off = null
  run = null
}

function move(_, ms) {
  // The menu or the scrollbar moved the page: that goes first.
  if (Math.abs(window.scrollY - shown) > 4) {
    stop()
    return
  }
  const done = advance(run, Math.min(50, ms), window.innerHeight)
  scrollToY(run.y, { immediate: true })
  shown = window.scrollY
  if (done) stop()
}

// One swipe. direction: 1 onwards, -1 back.
export function step(direction) {
  const now = performance.now()
  run = addSwipe(run, { direction, gap: now - before, places: placesOnPage(), y: run?.y ?? window.scrollY })
  before = now
  if (!run || off) return
  shown = window.scrollY
  off = subscribeFrame(move)
}

const KEYS = { ArrowDown: 1, PageDown: 1, ArrowUp: -1, PageUp: -1 }
const scrollsItself = (target) => Boolean(target.closest?.('[data-lenis-prevent]')) // the open menu

export function useSwipes() {
  useEffect(() => {
    if (prefersReducedMotion()) return undefined
    const startsSwipe = swipeReader()
    let touch = null

    const onWheel = (event) => {
      if (event.ctrlKey || scrollsItself(event.target) || Math.abs(event.deltaX) > Math.abs(event.deltaY)) return
      event.preventDefault()
      event.stopPropagation() // Lenis would scroll as well
      if (startsSwipe(event.deltaY * (event.deltaMode === 1 ? 33 : 1), event.timeStamp)) step(Math.sign(event.deltaY))
    }
    const onTouchStart = ({ touches, target }) => {
      touch = touches.length === 1 && !scrollsItself(target) ? { x: touches[0].clientX, y: touches[0].clientY, done: false } : null
    }
    const onTouchMove = (event) => {
      if (!touch || event.touches.length !== 1) return // two fingers: zoom
      const [x, y] = [touch.x - event.touches[0].clientX, touch.y - event.touches[0].clientY]
      if (event.cancelable) event.preventDefault()
      if (touch.done || Math.abs(y) < TOUCH || Math.abs(x) > Math.abs(y)) return
      touch.done = true
      step(Math.sign(y))
    }
    const onKey = (event) => {
      if (event.ctrlKey || event.altKey || event.metaKey || event.defaultPrevented || scrollsItself(event.target)) return
      if (event.target.closest?.('input, textarea, select, [contenteditable]')) return
      const space = event.key === ' ' && !event.target.closest?.('button, a')
      const direction = space ? (event.shiftKey ? -1 : 1) : KEYS[event.key]
      if (!direction) return
      event.preventDefault()
      if (!event.repeat || heldLongEnough(before, performance.now())) step(direction)
    }

    const first = { capture: true, passive: false }
    window.addEventListener('wheel', onWheel, first)
    window.addEventListener('touchstart', onTouchStart, { passive: true })
    window.addEventListener('touchmove', onTouchMove, first)
    window.addEventListener('keydown', onKey)
    return () => {
      stop()
      window.removeEventListener('wheel', onWheel, first)
      window.removeEventListener('touchstart', onTouchStart)
      window.removeEventListener('touchmove', onTouchMove, first)
      window.removeEventListener('keydown', onKey)
    }
  }, [])
}
