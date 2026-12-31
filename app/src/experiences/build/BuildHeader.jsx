// BUILD · The navigation the site already has, in two states: over the opening picture the
// main menu (DeskNav.jsx), and from the first part on a thin bar with the topics inside the
// PC (PcNav.jsx), in the order in which the computer is built. Narrow screens have a "Menu" button with both lists.
import { useEffect, useLayoutEffect, useRef, useState } from 'react'
import logo from '../../assets/mindpros-logo.svg'
import { scrollToY } from '../../core/scrolling/LenisProvider'
import { LINKS } from '../phase00/deskLinks'
import { jumpTo, startOf } from '../phase00/jump'
import { CHAPTERS, topicOf } from '../phase00/pcScenes.config'
import { arriveAt, OPENING, restsOf, RETURN, SCENES } from './story'
import styles from './header.module.css'

// The last scene has no topic of its own: the one before it stays marked.
const STOPS = SCENES.map((scene) => ({
  ...(CHAPTERS.find((chapter) => chapter.scene === scene.id)
    ?? (scene !== SCENES.at(-1) && { scene: scene.id, label: scene.name, part: 'pump' })),
  arrive: arriveAt(scene),
}))
  .filter(({ scene }) => scene)
  // Engagement Model and Engagement Process share one button.
  .map((stop) => (['P03-C03', 'P01-C06'].includes(stop.scene) ? { ...stop, part: 'engagement' } : stop))
const TOPICS = [...new Set(STOPS.map(({ part }) => part))].map((part) => {
  const stops = STOPS.filter((stop) => stop.part === part)
  return { part, stops, name: part === 'engagement' ? 'Engagement' : topicOf(part) }
})
// The parts of the site on this page.
const HOME = { scene: OPENING.id, arrive: 0 }
const DESK = { scene: OPENING.id, arrive: restsOf(OPENING).at(-1) } // the computer's parts float: the way back out of the container
const PLACES = [HOME, ...STOPS, { scene: RETURN.id }]
const HERE = { '/': HOME, '/about': STOPS[1] }

const goTo = ({ scene, arrive }) => (
  scene === OPENING.id && !arrive && window.scrollY < window.innerHeight ? scrollToY(0) : jumpTo(scene, arrive)
)

function SiteLinks({ onGo }) {
  return (
    <ul className={styles.list}>
      {LINKS.map(({ label, path }) => (
        <li key={label}>
          {HERE[path] ? (
            <button type="button" className={styles.link} aria-current={path === '/' ? 'page' : undefined} onClick={() => onGo(HERE[path])}>{label}</button>
          ) : (
            <a className={styles.link} aria-disabled="true" title="Not on this test page">{label}</a>
          )}
        </li>
      ))}
    </ul>
  )
}

function TopicLinks({ now, open, onOpen, onGo }) {
  const { part: current } = STOPS.find(({ scene }) => scene === now) ?? {}
  return (
    <ul className={styles.list}>
      {TOPICS.map(({ part, stops, name }) => {
        const several = stops.length > 1
        return (
          <li key={part} className={styles.topic}>
            <button
              type="button"
              className={styles.link}
              aria-current={part === current ? 'true' : undefined}
              aria-expanded={several ? open === part : undefined}
              aria-controls={several ? `build-topic-${part}` : undefined}
              onClick={() => (several ? onOpen(open === part ? null : part) : onGo(stops[0]))}
            >
              {name}
              {several && <span className={styles.arrow} aria-hidden="true" />}
            </button>
            {several && (
              <ul id={`build-topic-${part}`} className={styles.menu} data-open={open === part}>
                {stops.map((stop) => (
                  <li key={stop.scene}>
                    <button type="button" className={styles.choice} aria-current={stop.scene === now ? 'true' : undefined} onClick={() => onGo(stop)}>{stop.label}</button>
                  </li>
                ))}
              </ul>
            )}
          </li>
        )
      })}
    </ul>
  )
}

export default function BuildHeader() {
  const header = useRef(null)
  const [now, setNow] = useState(OPENING.id)
  const [open, setOpen] = useState(null) // the part whose small list is open, or 'all' (narrow screens)
  const inside = now !== OPENING.id && now !== RETURN.id

  useLayoutEffect(() => {
    const update = () => {
      const y = window.scrollY + 2
      setNow(PLACES.findLast(({ scene }) => y >= startOf(scene))?.scene ?? OPENING.id)
    }
    update()
    window.addEventListener('scroll', update, { passive: true })
    window.addEventListener('resize', update)
    return () => {
      window.removeEventListener('scroll', update)
      window.removeEventListener('resize', update)
    }
  }, [])

  useEffect(() => {
    if (!open) return undefined
    const outside = (event) => { if (!header.current.contains(event.target)) setOpen(null) }
    const escape = (event) => { if (event.key === 'Escape') setOpen(null) }
    document.addEventListener('pointerdown', outside)
    document.addEventListener('keydown', escape)
    return () => {
      document.removeEventListener('pointerdown', outside)
      document.removeEventListener('keydown', escape)
    }
  }, [open])

  const go = (stop) => {
    setOpen(null)
    goTo(stop)
  }

  return (
    <header ref={header} className={styles.header} data-menu={open === 'all'}>
      <a href="#main-content" className={styles.skip}>Skip to content</a>
      <div className={styles.bar}>
        {inside && (
          <button type="button" className={styles.back} aria-label="Back to the desk" onClick={() => go(DESK)}>
            <span className={styles.arrow} aria-hidden="true" />Back
          </button>
        )}
        <nav className={styles.wide} aria-label={inside ? 'Inside MindPROS' : 'Main navigation'}>
          {inside
            ? <TopicLinks now={now} open={open} onOpen={setOpen} onGo={go} />
            : <SiteLinks onGo={go} />}
        </nav>
        <button type="button" className={styles.toggle} aria-expanded={open === 'all'} aria-controls="build-menu" onClick={() => setOpen(open === 'all' ? null : 'all')}>
          {open === 'all' ? 'Close' : 'Menu'}
        </button>
        <button type="button" className={styles.logo} aria-label="MindPROS home" onClick={() => go(HOME)}>
          <img src={logo} alt="" width="920" height="340" />
        </button>
      </div>
      <nav id="build-menu" className={styles.sheet} data-open={open === 'all'} data-lenis-prevent aria-label="Menu">
        <SiteLinks onGo={go} />
        <ul className={styles.list}>
          {STOPS.map((stop) => (
            <li key={stop.scene}>
              <button type="button" className={styles.link} aria-current={stop.scene === now ? 'true' : undefined} onClick={() => go(stop)}>{stop.label}</button>
            </li>
          ))}
        </ul>
      </nav>
    </header>
  )
}
