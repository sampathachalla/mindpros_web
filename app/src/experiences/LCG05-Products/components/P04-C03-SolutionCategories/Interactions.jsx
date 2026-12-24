// P04-C03 · Solution Categories (LCG05). The three categories as full-width
// rows: number, title and text on one side, the illustration on the other
// (alternating), drifting at a different depth from the text. Each
// illustration builds as its row scrolls in (animation.gsap.js), then keeps
// its quiet loop running only while the row is on screen.
import { useEffect, useId, useMemo, useRef } from 'react'
import editorial from '../../editorial.module.css'
import { ILLUSTRATIONS } from './art'
import { content } from './content'
import styles from './styles.module.css'

function Row({ index, category, motion }) {
  const uid = `p04c03${index}${useId().replace(/[^a-zA-Z0-9]/g, '')}`
  const markup = useMemo(() => ILLUSTRATIONS[index](uid), [index, uid])
  const ref = useRef(null)

  useEffect(() => {
    const el = ref.current
    if (!el || typeof IntersectionObserver === 'undefined') return undefined
    const io = new IntersectionObserver(([entry]) => {
      const { intro, idles } = motion.current
      const idle = idles?.[index]
      if (!idle) return
      if (entry.isIntersecting && intro?.progress() > 0.999) idle.play()
      else idle.pause()
    }, { threshold: 0.4 })
    io.observe(el)
    return () => io.disconnect()
  }, [index, motion])

  return (
    <article ref={ref} className={styles.row} data-card={index} aria-labelledby={`p04-c03-${category.id}`}>
      <div className={styles.text} data-fade>
        <span className={editorial.number}>{String(index + 1).padStart(2, '0')}</span>
        <h3 id={`p04-c03-${category.id}`} className={styles.title}>{category.title}</h3>
        <p className={styles.body}>{category.text}</p>
      </div>
      <figure className={styles.figure} data-speed={index % 2 ? '-0.12' : '0.12'}>
        <svg viewBox="0 0 480 300" aria-hidden="true" dangerouslySetInnerHTML={{ __html: markup }} />
      </figure>
    </article>
  )
}

export default function Interactions({ motion }) {
  return (
    <div className={styles.rows} data-rows>
      {content.categories.map((c, i) => (
        <Row key={c.id} index={i} category={c} motion={motion} />
      ))}
    </div>
  )
}
