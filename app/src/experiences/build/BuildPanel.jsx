// BUILD · The calm part after a film: a navy panel that rises over the last picture, with
// cards that stand still. A statement lights up word by word as it is scrolled through
// (used once on the page: the exception to text_style.md, section 5).
import { useLayoutEffect, useRef } from 'react'
import { getGSAP, prefersReducedMotion } from '../../core/animation/GSAPController'
import styles from './build.module.css'

const DIM = 0.22

export default function BuildPanel({ label, statement, cards }) {
  const words = useRef(null)

  useLayoutEffect(() => {
    if (!words.current || prefersReducedMotion()) return undefined
    const { gsap } = getGSAP()
    const ctx = gsap.context(() => {
      gsap.fromTo(words.current.children, { opacity: DIM }, {
        opacity: 1,
        ease: 'none',
        stagger: 0.5,
        scrollTrigger: { trigger: words.current, start: 'top 78%', end: 'bottom 45%', scrub: true },
      })
    })
    return () => ctx.revert()
  }, [])

  return (
    <section className={styles.panel} aria-label={label}>
      {statement && (
        <p ref={words} className={styles.reading}>
          {statement.split(' ').map((word, i) => <span key={i}>{word} </span>)}
        </p>
      )}
      <ul className={styles.cards}>
        {cards.map(({ label: mark, title, body }) => (
          <li key={title} className={styles.card}>
            {mark && <p className={styles.label}>{mark}</p>}
            <h3 className={styles.cardTitle}>{title}</h3>
            <p className={styles.cardBody}>{body}</p>
          </li>
        ))}
      </ul>
    </section>
  )
}
