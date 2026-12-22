// P04-C05 · AI Product Capabilities. Independent component test (vitest).
import { renderToString } from 'react-dom/server'
import { describe, expect, it } from 'vitest'
import Component from './index'
import { sceneConfig } from './scene.config'

describe('P04-C05', () => {
  it('renders its own section with the registered ids', () => {
    const html = renderToString(<Component />)
    expect(html).toContain('data-component-id="P04-C05"')
    expect(html).toContain('data-lcg-id="LCG05"')
  })

  it('points at its own delivery folder', () => {
    expect(sceneConfig.publicDir).toBe('LCG05/P04-C05')
  })
})
