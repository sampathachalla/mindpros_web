// Loads per-scene delivery manifests from public/cinematic. Paths inside a
// manifest are relative to the manifest's folder; they are resolved here into
// URLs carrying the asset version, so a republished asset is never stale.
import { versioned } from '../core/loading/AssetLoader'

const BASE = `${import.meta.env.BASE_URL ?? '/'}cinematic/`
const cache = new Map()

export function manifestUrl(publicDir) {
  return `${BASE}${publicDir}/manifest.json`
}

export function assetUrl(publicDir, relative, version) {
  if (!relative) return null
  if (/^(https?:)?\//.test(relative)) return versioned(relative, version)
  return versioned(`${BASE}${publicDir}/${relative}`, version)
}

function resolveVariant(variant, publicDir, version) {
  if (!variant) return null
  const out = { ...variant }
  if (variant.src) out.src = assetUrl(publicDir, variant.src, version)
  if (variant.poster) out.poster = assetUrl(publicDir, variant.poster, version)
  if (variant.still) out.still = assetUrl(publicDir, variant.still, version)
  if (Array.isArray(variant.srcset)) {
    out.srcset = variant.srcset.map((s) => ({ ...s, src: assetUrl(publicDir, s.src, version) }))
  }
  if (Array.isArray(variant.sources)) {
    out.sources = variant.sources.map((s) => ({ ...s, src: assetUrl(publicDir, s.src, version) }))
  }
  if (variant.pattern) out.baseUrl = `${BASE}${publicDir}/`
  out.version = version
  return out
}

// Light structural check at the trust boundary: manifests are files written by
// the sync tool, but they are still parsed input.
function validate(raw, publicDir) {
  if (!raw || typeof raw !== 'object') throw new Error(`Manifest for ${publicDir} is not an object`)
  if (typeof raw.scene_id !== 'string') throw new Error(`Manifest for ${publicDir} has no scene_id`)
  for (const key of ['desktop', 'mobile']) {
    const v = raw[key]
    if (v && !['static', 'frames', 'video'].includes(v.type)) {
      throw new Error(`Manifest ${raw.scene_id}.${key}.type "${v.type}" is not static, frames or video`)
    }
  }
  return raw
}

export async function loadManifest(publicDir, { reload = false, signal } = {}) {
  if (!reload && cache.has(publicDir)) return cache.get(publicDir)
  const url = reload ? `${manifestUrl(publicDir)}?t=${Date.now()}` : manifestUrl(publicDir)
  const response = await fetch(url, { signal, cache: reload ? 'no-store' : 'default' })
  if (!response.ok) throw new Error(`Manifest ${publicDir}: HTTP ${response.status}`)
  const raw = validate(await response.json(), publicDir)
  const version = raw.asset_version ?? null
  const manifest = {
    ...raw,
    publicDir,
    poster: assetUrl(publicDir, raw.poster, version),
    thumbnail: assetUrl(publicDir, raw.thumbnail, version),
    desktop: resolveVariant(raw.desktop, publicDir, version),
    mobile: resolveVariant(raw.mobile, publicDir, version),
    model: raw.model?.type === 'glb' && raw.model.src
      ? { ...raw.model, src: assetUrl(publicDir, raw.model.src, version) }
      : null,
    anchorsUrl: raw.anchors ? assetUrl(publicDir, raw.anchors, version) : null,
  }
  cache.set(publicDir, manifest)
  return manifest
}

export async function loadAnchors(manifest, { signal } = {}) {
  if (!manifest?.anchorsUrl) return []
  const response = await fetch(manifest.anchorsUrl, { signal })
  if (!response.ok) return []
  const data = await response.json()
  const list = Array.isArray(data?.anchors) ? data.anchors : []
  return list.filter((a) => typeof a?.id === 'string' && Number.isFinite(a.x) && Number.isFinite(a.y))
}

export function forgetManifest(publicDir) {
  if (publicDir) cache.delete(publicDir)
  else cache.clear()
}
