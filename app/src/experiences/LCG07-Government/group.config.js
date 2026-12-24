// LCG07 · Government. Group configuration and the one rule for who sees it:
// visitors only once the P05-C01 manifest is ACTIVE, development always.
import { useSceneManifest } from '../../hooks/cinematic/useCinematic'

export const COLORS = {
  midnight: '#07172e',
  silver: '#b7c4d4',
  gold: '#e6b75e',
  white: '#f2f6fc',
}

export const isLive = (manifest) => manifest?.status === 'ACTIVE' || import.meta.env.DEV

// For the desk: its left monitor shows LCG07 and leads into it.
export function useGovernmentLive() {
  return isLive(useSceneManifest('P05-C01').manifest)
}
