// Loads and decodes one image off the main thread where the browser allows it.
// Every load takes an AbortSignal so obsolete requests can be cancelled.

export async function loadImage(url, { signal } = {}) {
  const response = await fetch(url, { signal })
  if (!response.ok) throw new Error(`HTTP ${response.status} for ${url}`)
  const blob = await response.blob()
  signal?.throwIfAborted?.()
  if (typeof createImageBitmap === 'function') {
    const bitmap = await createImageBitmap(blob)
    if (signal?.aborted) {
      bitmap.close?.()
      throw new DOMException('Aborted', 'AbortError')
    }
    return { image: bitmap, width: bitmap.width, height: bitmap.height, bytes: bitmap.width * bitmap.height * 4 }
  }
  const objectUrl = URL.createObjectURL(blob)
  try {
    const img = new Image()
    img.src = objectUrl
    await img.decode()
    return { image: img, width: img.naturalWidth, height: img.naturalHeight, bytes: img.naturalWidth * img.naturalHeight * 4 }
  } finally {
    URL.revokeObjectURL(objectUrl)
  }
}

export function releaseImage(image) {
  image?.close?.()
}

export function isAbortError(error) {
  return error?.name === 'AbortError'
}

// Adds ?v=<version> so a republished asset is never served from a stale cache.
export function versioned(url, version) {
  if (!version) return url
  return `${url}${url.includes('?') ? '&' : '?'}v=${encodeURIComponent(version)}`
}
