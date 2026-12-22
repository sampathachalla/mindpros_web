// P09-C02 · Contact Channels. Independent component test (vitest).
import { renderToString } from 'react-dom/server'
import { describe, expect, it } from 'vitest'
import Component from './index'
import { sceneConfig } from './scene.config'

describe('P09-C02', () => {
  it('renders its own section with the registered ids', () => {
    const html = renderToString(<Component />)
    expect(html).toContain('data-component-id="P09-C02"')
    expect(html).toContain('data-lcg-id="LCG09"')
  })

  it('points at its own delivery folder', () => {
    expect(sceneConfig.publicDir).toBe('LCG09/P09-C02')
  })
})
