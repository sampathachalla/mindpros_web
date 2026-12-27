// PHASE00 · The navigation inside the PC: the topics in story order, on screen
// from the PC overview to the last topic. The current topic is blue. In the
// overview, pointing at a topic lights the dot on its part (PcOverview.jsx).
// Narrow screens have "See all 8 topics" instead.
import { useEffect, useLayoutEffect, useRef, useState } from 'react'
import { createPortal } from 'react-dom'
import { evenWay, startOf, travelTo } from './jump'
import { CHAPTERS, topicOf } from './pcScenes.config'
import SectionSteps from './SectionSteps'
import styles from './pcNav.module.css'

const TOPICS = [...new Set(CHAPTERS.map(({ part }) => part))]
  .map((part) => ({ part, scenes: CHAPTERS.filter((chapter) => chapter.part === part) }))

const WAY = evenWay([{ scene: 'PC-OVERVIEW', seconds: 2 }, ...CHAPTERS])

// arriving: the camera is on its last way in, the topics come in with it.
export default function PcNav({ arriving, lit, onLit, menu, onMenu }) {
  const [shown, setShown] = useState(false)
  const [scene, setScene] = useState(null) // the topic on screen; none in the overview
  const header = useRef(null)

  useLayoutEffect(() => {
    const update = () => {
      const y = window.scrollY + 2
      const inside = y >= startOf('PC-OVERVIEW', 0.04) && y < startOf('PC-EXIT')
      setShown(inside)
      setScene(inside ? CHAPTERS.findLast(({ scene: id }) => y >= startOf(id))?.scene ?? null : null)
      if (!inside) onMenu(false)
    }
    update()
    window.addEventListener('scroll', update, { passive: true })
    window.addEventListener('resize', update)
    return () => {
      window.removeEventListener('scroll', update)
      window.removeEventListener('resize', update)
    }
  }, [onMenu, arriving])

  useEffect(() => {
    if (!menu) return undefined
    const outside = (event) => { if (!header.current?.contains(event.target)) onMenu(false) }
    const escape = (event) => { if (event.key === 'Escape') onMenu(false) }
    document.addEventListener('pointerdown', outside)
    document.addEventListener('keydown', escape)
    return () => {
      document.removeEventListener('pointerdown', outside)
      document.removeEventListener('keydown', escape)
    }
  }, [menu, onMenu])

  const go = (id) => {
    onMenu(false)
    travelTo(WAY, id)
  }
  const now = CHAPTERS.find((chapter) => chapter.scene === scene)?.part

  return createPortal(
    <header ref={header} className={styles.header} data-shown={shown || arriving}>
      <nav aria-label="Inside MindPROS">
        <ul className={styles.list}>
          {TOPICS.map(({ part, scenes }, i) => {
            const several = scenes.length > 1
            return (
              <li key={part} className={styles.item} style={{ '--i': i }} onPointerEnter={() => onLit(part)} onPointerLeave={() => onLit(null)} onFocus={() => onLit(part)} onBlur={() => onLit(null)}>
                <button
                  type="button"
                  className={styles.link}
                  data-lit={part === (lit ?? now)}
                  aria-current={part === now ? 'true' : undefined}
                  aria-expanded={several ? menu : undefined}
                  aria-controls={several ? 'pc-nav-menu' : undefined}
                  onClick={() => (several ? onMenu(!menu) : go(scenes[0].scene))}
                >
                  {topicOf(part)}
                  {several && <span className={styles.arrow} aria-hidden="true" />}
                </button>
                {several && (
                  <ul id="pc-nav-menu" className={styles.menu} data-open={menu}>
                    {scenes.map(({ scene: id, label }) => (
                      <li key={id}>
                        <button type="button" className={styles.choice} aria-current={id === scene ? 'true' : undefined} onClick={() => go(id)}>{label}</button>
                      </li>
                    ))}
                  </ul>
                )}
              </li>
            )
          })}
        </ul>
      </nav>
      <SectionSteps name="About Us" from={TOPICS.length} />
    </header>,
    document.body,
  )
}
