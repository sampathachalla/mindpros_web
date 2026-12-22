// P05-C04 · Government Delivery Process. Independent component test (vitest).
import { renderToString } from 'react-dom/server'
import { describe, expect, it } from 'vitest'
import Component from './index'
import { sceneConfig } from './scene.config'

describe('P05-C04', () => {
  it('renders its own section with the registered ids', () => {
    const html = renderToString(<Component />)
    expect(html).toContain('data-component-id="P05-C04"')
    expect(html).toContain('data-lcg-id="LCG07"')
  })

  it('points at its own delivery folder', () => {
    expect(sceneConfig.publicDir).toBe('LCG07/P05-C04')
  })
})
