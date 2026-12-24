// P05-C01 · Government Introduction (LCG07). The stage stays pinned while the
// scroll plays the camera; the last part holds still for reading.
import { MARKERS } from '../../group.timeline'

export const scrollConfig = { distance: '450vh', pin: true, scrub: true }

// Below this height the text needs normal page scrolling: a still, no pin.
export const PIN_MIN_HEIGHT = 620

const ARRIVED = 0.72 // share of the scroll at which the camera stops

export const frameAt = (progress) => MARKERS.LCG07_M02 * Math.min(1, progress / ARRIVED)
