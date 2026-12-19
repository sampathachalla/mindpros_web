import { useLayoutEffect, useRef } from 'react'
import gsap from 'gsap'
import { lcg01Config } from './LCG01Config'
import Scene01Hero from './scenes/Scene01Hero'
import Scene02Introduction from './scenes/Scene02Introduction'
import Scene03Philosophy from './scenes/Scene03Philosophy'

const content = { awakening: Scene01Hero, ecosystem: Scene02Introduction, intelligence: Scene03Philosophy }
const textEase = gsap.parseEase('sine.inOut')

function reveal(frame, [first, last]) {
  const phase = Math.min(1, Math.max(0, (frame - first) / (last - first)))
  return textEase(phase)
}

function setReveal(node, value, distance, opacity = value) {
  node.style.opacity = opacity
  node.style.visibility = opacity === 0 ? 'hidden' : ''
  node.style.transform = value === 1 ? '' : `translateY(${(1 - value) * distance}px)`
}

function prepareHero(hero) {
  const cues = lcg01Config.hero
  const title = hero.querySelector('[data-hero-title]')
  const heading = hero.querySelector('[data-hero-heading]')
  const lines = Array.from(hero.querySelectorAll('[data-hero-line]'))
  const requirement = hero.querySelector('[data-hero-requirement]')
  const capability = hero.querySelector('[data-hero-capability]')
  const summary = hero.querySelector('[data-hero-summary]')
  const tour = hero.querySelector('[data-hero-tour]')
  const steps = cues.tour.map((cue) => ({ ...cue, node: tour.querySelector(`[data-hero-step="${cue.id}"]`) }))
  const tourEnter = steps[0].enter
  const tourExit = steps[steps.length - 1].exit
  tour.hidden = false

  function crossfade(node, frame, enter, exit) {
    const leaving = frame >= exit[0]
    setReveal(node, leaving ? 1 - reveal(frame, exit) : reveal(frame, enter), leaving ? -10 : 14)
  }

  return {
    nodes: [summary, title, heading, ...lines, requirement, capability, tour, ...steps.map(({ node }) => node)],
    reset() {
      tour.hidden = true
    },
    update(frame) {
      const returning = frame >= cues.summaryReturn[0]
      setReveal(summary, returning ? reveal(frame, cues.summaryReturn) : 1 - reveal(frame, cues.summaryExit), returning ? 14 : -10)
      crossfade(tour, frame, tourEnter, tourExit)
      steps.forEach(({ node, enter, exit }) => crossfade(node, frame, enter, exit))
      const awakening = reveal(frame, cues.title)
      setReveal(title, awakening, 8, cues.initialTitleOpacity + (1 - cues.initialTitleOpacity) * awakening)
      heading.style.visibility = frame > cues.heading[0][0] ? '' : 'hidden'
      lines.forEach((line, index) => setReveal(line, reveal(frame, cues.heading[index]), 24))
      setReveal(requirement, reveal(frame, cues.requirement), 10)
      setReveal(capability, reveal(frame, cues.capability), 10)
    },
  }
}

function preparePhilosophy(chapter, stage) {
  const beats = lcg01Config.philosophy.beats.map((cue) => {
    const node = chapter.querySelector(`[data-philosophy-beat="${cue.id}"]`)
    const elements = ['title', 'description'].map((part) => ({
      node: node.querySelector(`[data-philosophy-${part}]`), range: cue[part],
    }))
    const heading = node.querySelector('[data-philosophy-heading]')
    const lines = Array.from(heading.querySelectorAll('[data-philosophy-line]'))
    const [start, end] = cue.heading
    const stagger = lines.length === 1 ? 0 : Math.min(4, (end - start) / lines.length / 2)
    lines.forEach((line, index) => elements.push({
      node: line,
      range: [start + index * stagger, end - (lines.length - index - 1) * stagger],
    }))
    return { cue, node, heading, elements }
  })
  let active

  return {
    nodes: beats.flatMap(({ node, heading, elements }) => [node, heading, ...elements.map((element) => element.node)]),
    reset() {
      delete stage.dataset.philosophy
      beats.forEach(({ node }) => { node.hidden = false })
    },
    update(frame) {
      const beat = beats.find(({ cue }) => !cue.exit || frame < cue.exit[1])
      if (stage.dataset.philosophy !== beat.cue.id) stage.dataset.philosophy = beat.cue.id
      if (beat !== active) {
        beats.forEach(({ node }) => { node.hidden = node !== beat.node })
        active = beat
      }
      const opacity = beat.cue.exit ? 1 - reveal(frame, beat.cue.exit) : 1
      setReveal(beat.node, opacity, -10)
      beat.heading.style.visibility = frame > beat.cue.heading[0] ? '' : 'hidden'
      beat.elements.forEach(({ node, range }) => setReveal(node, reveal(frame, range), 14))
      return beat.cue.id === 'fit' ? opacity * reveal(frame, beat.cue.title) : 0
    },
  }
}

export default function LCG01Content({ animated, playheadRef, updateTextRef }) {
  const contentRef = useRef(null)

  useLayoutEffect(() => {
    if (!animated) return
    const { heroExit, title, heading, description } = lcg01Config.introduction
    const introExit = lcg01Config.philosophy.introductionExit
    const content = contentRef.current
    const stage = content.parentElement
    const chapters = Array.from(content.children)
    const [hero, intro, philosophy] = chapters
    const heroText = prepareHero(hero)
    const philosophyText = preparePhilosophy(philosophy, stage)
    const label = intro.querySelector('[data-intro-title]')
    const headingNode = intro.querySelector('[data-intro-heading]')
    const lines = Array.from(intro.querySelectorAll('[data-intro-line]'))
    const paragraph = intro.querySelector('[data-intro-description]')
    let visibleScene

    function update({ frame }) {
      const nextScene = frame < heroExit[1] ? 0 : frame < introExit[1] ? 1 : 2
      if (visibleScene !== nextScene) {
        chapters.forEach((chapter, index) => { chapter.hidden = index !== nextScene })
        if (nextScene !== 2) delete stage.dataset.philosophy
        visibleScene = nextScene
      }

      let scrim = reveal(frame, [heroExit[0], title[1]])
      // The left shade stays off from the introduction until the next copy arrives there.
      let leftShade = 1 - scrim
      if (nextScene === 0) {
        heroText.update(frame)
        setReveal(hero, 1 - reveal(frame, heroExit), -14)
      } else if (nextScene === 1) {
        const opacity = 1 - reveal(frame, introExit)
        setReveal(intro, opacity, -12)
        scrim *= opacity
        setReveal(label, reveal(frame, title), 10)
        headingNode.style.visibility = frame > heading[0][0] ? '' : 'hidden'
        lines.forEach((line, index) => setReveal(line, reveal(frame, heading[index]), 22))
        setReveal(paragraph, reveal(frame, description), 10)
      } else {
        scrim = philosophyText.update(frame)
        leftShade = reveal(frame, lcg01Config.philosophy.beats[0].title) * (1 - scrim)
      }
      stage.style.setProperty('--lcg01-intro-scrim', scrim)
      stage.style.setProperty('--lcg01-left-shade', leftShade)
    }

    updateTextRef.current = update
    update(playheadRef.current)
    return () => {
      updateTextRef.current = null
      stage.style.removeProperty('--lcg01-intro-scrim')
      stage.style.removeProperty('--lcg01-left-shade')
      heroText.reset()
      philosophyText.reset()
      chapters.forEach((chapter) => { chapter.hidden = false })
      for (const node of [hero, ...heroText.nodes, intro, label, headingNode, ...lines, paragraph, ...philosophyText.nodes]) {
        node.style.removeProperty('opacity')
        node.style.removeProperty('visibility')
        node.style.removeProperty('transform')
      }
    }
  }, [animated, playheadRef, updateTextRef])

  return (
    <div className="lcg01-content" ref={contentRef}>
      {lcg01Config.scenes.map(({ id, text }) => {
        const Scene = content[id]

        return (
          <div key={id} className="lcg01-chapter" data-align={text} data-chapter={id}>
            <Scene />
          </div>
        )
      })}
    </div>
  )
}
