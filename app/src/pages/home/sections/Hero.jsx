import { useContext, useEffect, useRef, useState } from 'react'
import { HeadingLevelContext } from '../../../components/PageHeading'
import HeroCopy from './hero/HeroCopy'
import HeroHub from './hero/HeroHub'
import HeroNetwork from './hero/HeroNetwork'
import { PILLARS, STORY_COUNT } from './hero/heroScenes'
import useHeroStory from './hero/useHeroStory'
import './hero/hero.css'

export default function Hero() {
  const pageLevel = useContext(HeadingLevelContext)
  const TitleTag = pageLevel === 2 ? 'h3' : 'h2'
  const titleId = 'section-1.1-title'
  const pinRef = useRef(null)
  const sceneRefs = useRef([])
  const { mode, activeScene, goToScene } = useHeroStory({ pinRef, sceneRefs })
  const [entered, setEntered] = useState(mode !== 'cinematic')
  const [settled, setSettled] = useState(mode !== 'cinematic')
  const [inView, setInView] = useState(true)

  useEffect(() => {
    if (mode !== 'cinematic') {
      setEntered(true)
      setSettled(true)
      return undefined
    }

    setEntered(false)
    setSettled(false)
    const frame = window.requestAnimationFrame(() => setEntered(true))
    const settleTimer = window.setTimeout(() => setSettled(true), 1600)

    return () => {
      window.cancelAnimationFrame(frame)
      window.clearTimeout(settleTimer)
    }
  }, [mode])

  useEffect(() => {
    const node = pinRef.current
    if (mode === 'reduced' || !node) return undefined

    const observer = new IntersectionObserver(
      ([entry]) => setInView(entry.isIntersecting),
      { rootMargin: '20% 0px' },
    )
    observer.observe(node)
    return () => observer.disconnect()
  }, [mode])

  const showNetwork = mode !== 'reduced'
  const storyIndex = mode === 'cinematic' ? activeScene : activeScene - 1

  return (
    <section
      id="section-1.1"
      aria-labelledby={titleId}
      className="hero-root"
      data-mode={mode}
    >
      <div ref={pinRef} className="hero-pin">
        <div className="hero-layout">
          <HeroCopy
            mode={mode}
            activeScene={activeScene}
            titleId={titleId}
            TitleTag={TitleTag}
            sceneRefs={sceneRefs}
          />
          {showNetwork ? (
            <HeroNetwork
              activeScene={storyIndex}
              onSelect={(story) => goToScene(mode === 'cinematic' ? story : story + 1)}
              playing={inView}
              simple={mode !== 'cinematic'}
            />
          ) : (
            <HeroHub
              sceneIndex={activeScene}
              mode={mode}
              entered={entered}
              settled={settled}
              onSelectPillar={goToScene}
            />
          )}
        </div>
        {mode !== 'reduced' ? (
          <nav className={`hero-rail${storyIndex >= STORY_COUNT - 1 ? ' is-complete' : ''}`} aria-label="Delivery disciplines">
            {PILLARS.map((pillar, index) => {
              const connected = storyIndex >= STORY_COUNT - 1
              const state = connected
                ? 'is-done'
                : storyIndex === pillar.story
                  ? 'is-active'
                  : storyIndex > pillar.story
                    ? 'is-done'
                    : ''
              return (
                <button
                  key={pillar.id}
                  type="button"
                  className={`hero-rail-step ${state}`}
                  aria-current={state === 'is-active' ? 'step' : undefined}
                  onClick={() => goToScene(mode === 'cinematic' ? pillar.story : pillar.scene)}
                >
                  <span className="hero-rail-num">{String(index + 1).padStart(2, '0')}</span>
                  <span className="hero-rail-name">{pillar.name}</span>
                </button>
              )
            })}
          </nav>
        ) : null}
      </div>
    </section>
  )
}
