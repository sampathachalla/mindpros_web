// BUILD · The navigation the site already has, in two states: over the opening picture the
// main menu (DeskNav.jsx), and from the first part on a thin bar with the topics inside the
// PC (PcNav.jsx), in the order in which the computer is built. The line under the bar
// fills up as the computer is finished. Narrow screens have a "Menu" button with both lists.
import { useEffect, useLayoutEffect, useRef, useState } from 'react'
import logo from '../../assets/mindpros-logo.svg'
import { scrollToY } from '../../core/scrolling/LenisProvider'
import { DEVICE_STOPS } from '../devices/stops'
import { LINKS } from '../phase00/deskLinks'
import { jumpTo, startOf } from '../phase00/jump'
import { CHAPTERS, topicOf } from '../phase00/pcScenes.config'
import { CONTACT } from './contact'
import { arriveAt, SCENES } from './story'
import styles from './header.module.css'

// The last scene has no topic of its own: the one before it stays marked.
const PC_STOPS = SCENES.map((scene) => ({ ...CHAPTERS.find((chapter) => chapter.scene === scene.id), arrive: arriveAt(scene) })).filter(({ scene }) => scene)
const STOPS = [...PC_STOPS, ...DEVICE_STOPS]
const TOPICS = [...new Set(STOPS.map(({ part }) => part))].map((part) => {
  const stops = STOPS.filter((stop) => stop.part === part)
  const [{ group, label }] = stops
  return { part, stops, group, name: group ? label : topicOf(part) }
})
// The parts of the site on this page. The bar shows the topics of the group the visitor is in.
const HERE = { '/': STOPS[0], '/about': STOPS[1], '/capabilities': DEVICE_STOPS[0], '/insights': DEVICE_STOPS.find(({ group }) => group === 'LCG04') }

const goTo = ({ scene, arrive }) => (
  scene === SCENES[0].id && window.scrollY < window.innerHeight ? scrollToY(0) : jumpTo(scene, scene === SCENES[0].id ? 0 : arrive)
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
  const { part: current, group: here } = STOPS.find(({ scene }) => scene === now) ?? {}
  return (
    <ul className={styles.list}>
      {TOPICS.filter(({ group }) => group === here).map(({ part, stops, name }) => {
        const several = stops.length > 1
        return (
          <li key={part} className={styles.topic}>
            <button
              type="button"
              className={styles.link}
              aria-current={part === current ? 'true' : undefined}
              aria-expanded={several ? open : undefined}
              aria-controls={several ? 'build-who' : undefined}
              onClick={() => (several ? onOpen(!open) : onGo(stops[0]))}
            >
              {name}
              {several && <span className={styles.arrow} aria-hidden="true" />}
            </button>
            {several && (
              <ul id="build-who" className={styles.menu} data-open={open}>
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
  const line = useRef(null)
  const [now, setNow] = useState(SCENES[0].id)
  const [open, setOpen] = useState(null) // 'who' (the small list) or 'all' (narrow screens)
  const [moved, setMoved] = useState(false)
  const inside = now !== SCENES[0].id

  useLayoutEffect(() => {
    const update = () => {
      const y = window.scrollY + 2
      const length = document.documentElement.scrollHeight - window.innerHeight
      line.current.style.transform = `scaleX(${length > 0 ? Math.min(1, window.scrollY / length) : 0})`
      setMoved(window.scrollY > 24)
      setNow(STOPS.findLast(({ scene }) => y >= startOf(scene))?.scene ?? SCENES[0].id)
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
    <header ref={header} className={styles.header} data-solid={moved || open === 'all'} data-inside={inside}>
      <a href="#main-content" className={styles.skip}>Skip to content</a>
      <div className={styles.bar}>
        <button type="button" className={styles.logo} aria-label="MindPROS home" onClick={() => go(STOPS[0])}>
          <img src={logo} alt="" width="920" height="340" />
        </button>
        <nav className={styles.wide} aria-label={inside ? 'Inside MindPROS' : 'Main navigation'}>
          {inside
            ? <TopicLinks now={now} open={open === 'who'} onOpen={(on) => setOpen(on ? 'who' : null)} onGo={go} />
            : <SiteLinks onGo={go} />}
        </nav>
        <a className={styles.action} href={CONTACT}>Discuss a project</a>
        <button type="button" className={styles.toggle} aria-expanded={open === 'all'} aria-controls="build-menu" onClick={() => setOpen(open === 'all' ? null : 'all')}>
          {open === 'all' ? 'Close' : 'Menu'}
        </button>
      </div>
      <div className={styles.line} aria-hidden="true"><span ref={line} /></div>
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
