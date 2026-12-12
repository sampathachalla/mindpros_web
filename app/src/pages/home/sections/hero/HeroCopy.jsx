import { Link } from 'react-router-dom'
import { HERO_SCENES, STORY_SCENES } from './heroScenes'

const focusRing =
  'rounded-sm focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-sky-300'

function WordLine({ text, accent = [] }) {
  return text.split(' ').map((word, index) => (
    <span
      key={`${word}-${index}`}
      className={accent.includes(word) ? 'hero-word is-accent' : 'hero-word'}
    >
      {word}
      {index < text.split(' ').length - 1 ? '\u00a0' : ''}
    </span>
  ))
}

function ConnectedTitle({ TitleTag = 'p', titleId }) {
  return (
    <TitleTag id={titleId} className="hero-title hero-title-connected">
      <span className="hero-line">Four disciplines.</span>
      {' '}
      <span className="hero-line is-accent">One accountable</span>
      {' '}
      <span className="hero-line is-accent">partner.</span>
    </TitleTag>
  )
}

function HeroSceneCopy({ scene, TitleTag = 'p', titleId, showContact = false }) {
  return (
    <div className="hero-copy-block" data-scene={scene.index}>
      <p className="text-sm font-semibold uppercase tracking-[0.22em] text-sky-300">
        {scene.kicker}
      </p>
      {scene.id === 'connected' ? (
        <ConnectedTitle TitleTag={TitleTag} titleId={titleId} />
      ) : (
        <TitleTag id={titleId} className="hero-title">
          <WordLine text={scene.title} accent={scene.accent} />
        </TitleTag>
      )}
      <p className="hero-body mt-6 max-w-lg text-lg leading-8 text-slate-300 md:text-xl md:leading-9">
        {scene.body}
      </p>
      {showContact ? (
        <Link
          to={{ pathname: '/', hash: '#section-9' }}
          className={`mt-8 inline-flex w-fit items-center border-b border-sky-300 pb-1 text-lg font-medium text-sky-300 hover:text-sky-200 ${focusRing}`}
        >
          Contact
        </Link>
      ) : null}
    </div>
  )
}

export default function HeroCopy({ mode, activeScene, titleId, TitleTag, sceneRefs }) {
  if (mode === 'cinematic') {
    const scene = STORY_SCENES[activeScene] ?? STORY_SCENES[0]
    return (
      <div className="hero-copy" aria-live="polite">
        <HeroSceneCopy
          key={scene.id}
          scene={scene}
          TitleTag={TitleTag}
          titleId={titleId}
          showContact={scene.id === 'connected'}
        />
      </div>
    )
  }

  return (
    <div className="hero-copy hero-copy-stack">
      {HERO_SCENES.map((scene, index) => (
        <article
          key={scene.id}
          ref={(node) => {
            sceneRefs.current[index] = node
          }}
          data-scene={scene.index}
          className="hero-copy-block hero-copy-static"
          aria-labelledby={index === 0 ? titleId : undefined}
        >
          <HeroSceneCopy
            scene={scene}
            TitleTag={index === 0 ? TitleTag : 'h4'}
            titleId={index === 0 ? titleId : undefined}
            showContact={scene.id === 'connected'}
          />
        </article>
      ))}
    </div>
  )
}
