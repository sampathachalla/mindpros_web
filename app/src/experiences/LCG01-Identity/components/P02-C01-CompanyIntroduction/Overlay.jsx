// P02-C01 · Company introduction (LCG01). HTML text over the pinned stage.
import { createPortal } from 'react-dom'
import { useSceneText } from '../../../../hooks/cinematic/useSceneText'
import { createAnimation } from './animation.gsap'
import { content } from './content'
import styles from './styles.module.css'

export default function Overlay() {
  const { ref, visible, stageEl } = useSceneText(createAnimation)
  if (!visible) return null
  return createPortal(
    <div ref={ref} className={styles.overlay} data-story-text>
      <div className={styles.shade} />
      <div className={styles.copy} data-copy>
        <p className={styles.eyebrow} data-eyebrow>{content.eyebrow}</p>
        <h2 className={styles.headline}>
          {content.headline.map((line, i) => (
            <span key={line} className={styles.mask}>
              <span className={i ? styles.accent : undefined} data-line>{line}{i ? '' : ' '}</span>
            </span>
          ))}
        </h2>
        <p className={styles.paragraph} data-paragraph>
          {content.paragraph.map(({ text, mark, area }) => (
            <span key={text} className={mark ? styles.mark : undefined} data-mark={mark} data-area={area}>{text}</span>
          ))}
        </p>
      </div>
    </div>,
    stageEl,
  )
}