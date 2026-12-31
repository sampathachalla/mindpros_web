// BUILD · The texts over the films. Each kind has the same order: label, title, one
// paragraph. The first words of a paragraph are bright and the rest is quiet. A part of a text can
// come in a later step than the text itself ('on' in story.js); it then stays until the text goes.
import { useLayoutEffect, useRef } from 'react'
import Arrow from '../../components/Arrow'
import { CONTACT } from './contact'
import styles from './build.module.css'

const joined = (lines) => (Array.isArray(lines) ? lines.join(' ') : lines)

function TwoTone({ text, lead = '', className }) {
  const split = text.startsWith(lead) ? lead.length : 0
  return <p className={className}>{split > 0 && <strong>{text.slice(0, split)}</strong>}{split > 0 ? <span>{text.slice(split)}</span> : text}</p>
}

// 'blue' words of a title are in the accent colour.
function Title({ text, blue }) {
  const at = blue ? text.indexOf(blue) : -1
  if (at < 0) return text
  return <>{text.slice(0, at)}<span className={styles.blue}>{blue}</span>{text.slice(at + blue.length)}</>
}

export function Action({ label, arrow, primary, onClick, href }) {
  const look = primary ? styles.primary : styles.secondary
  return onClick
    ? <button type="button" className={look} onClick={onClick}>{label} <Arrow to={arrow} /></button>
    : <a className={look} href={href}>{label} <Arrow to={arrow} /></a>
}

// The attributes of a part that comes in step 'on'. One without a step of its own comes with the text (TextMotion.js).
const partOf = (className, step, on) => (on === undefined
  ? { className }
  : { className: `${className} ${styles.part}`, 'data-own-motion': true, 'data-on': step >= on })

// The label holds the company name and the tagline: the name stands over the title, the tagline on the right.
// The title comes line by line, one line each step.
function Hero({ eyebrow, headline, blue, step }) {
  const [company, tagline] = eyebrow.split(' \u2014 ')
  return (
    <>
      <p className={`${styles.label} ${styles.company}`}>{company}</p>
      <h1 className={styles.hero} data-own-motion>
        {headline.map((line, i) => <span key={line} {...partOf(styles.line, step, i + 1)}><Title text={line} blue={blue} />{' '}</span>)}
      </h1>
      <div className={styles.heroSide}>
        <p className={styles.label}>{tagline}</p>
      </div>
    </>
  )
}

// paragraph: a text in pieces; the words of its areas turn blue one after the other ('lit' of them are on).
function Areas({ paragraph, lit }) {
  const areas = paragraph.filter(({ area }) => area)
  return paragraph.map((part, i) => {
    if (part.mark) return <strong key={i}>{part.text}</strong>
    if (part.area) return <span key={i} className={styles.area} data-lit={areas.indexOf(part) < lit}>{part.text}</span>
    return part.text
  })
}

function Opening({ eyebrow, headline, text, lead, paragraph, partner, blue, on = {}, step, lit }) {
  return (
    <>
      {eyebrow && <p className={styles.label}>{eyebrow}</p>}
      <h2 {...partOf(styles.title, step, on.title)}><Title text={joined(headline)} blue={blue} /></h2>
      {text && (on.text === undefined
        ? <TwoTone className={styles.body} text={text} lead={lead} />
        : <div {...partOf(styles.side, step, on.text)}><TwoTone className={styles.body} text={text} lead={lead} /></div>)}
      {paragraph && <p {...partOf(styles.body, step, on.text)}><Areas paragraph={paragraph} lit={lit} /></p>}
      {partner && (
        <div {...partOf(styles.heroSide, step, on.partner)}>
          <p className={styles.label}>{partner.label}</p>
          <p className={styles.company}>{partner.name}</p>
        </div>
      )}
    </>
  )
}

// The hero goes on: its point on the left, then the text on the right, then the button.
function Support({ point, text, lead, actions, on, step }) {
  const [, discuss] = actions // the first one leads to the capabilities, which are not on the page yet
  return (
    <>
      <p className={styles.point}>{point}</p>
      <div {...partOf(styles.side, step, on.text)}><TwoTone className={styles.body} text={text} lead={lead} /></div>
      <div {...partOf(styles.actions, step, on.actions)}>
        <Action {...discuss} href={CONTACT} />
      </div>
    </>
  )
}

function Caption({ label, title, body, lead, blue }) {
  return (
    <>
      {label && <p className={styles.label}>{label}</p>}
      <h3 className={styles.captionTitle}><Title text={title} blue={blue} /></h3>
      <TwoTone className={styles.body} text={body} lead={lead} />
    </>
  )
}

// Captions that stay: each step adds one. The titles grow downwards on the left; on the right each
// new text comes in at the bottom and moves the ones before it up. The newest is bright; in the step
// after the last one all are, and the 'line' (optional) comes below the object.
function Growing({ items, from, step, line }) {
  const texts = useRef(null)
  const shown = Math.max(0, Math.min(items.length, step - from + 1))
  const all = step - from >= items.length

  useLayoutEffect(() => {
    const list = texts.current
    if (!list) return undefined
    // The texts have their final places; until all are there, the list stands lower.
    const place = () => {
      const last = list.children[Math.max(0, shown - 1)]
      list.style.setProperty('--drop', `${list.offsetHeight - last.offsetTop - last.offsetHeight}px`)
    }
    place()
    const watcher = new ResizeObserver(place)
    watcher.observe(list)
    return () => watcher.disconnect()
  }, [shown])

  if (step === Infinity) return items.map((item) => <Caption key={item.title} {...item} />) // reduced motion
  const state = (i) => ({ 'data-on': i < shown, 'data-now': i === shown - 1 })
  return (
    <>
      <ol className={styles.growingTitles} data-own-motion data-all={all}>
        {items.map(({ label, title }, i) => (
          <li key={title} {...state(i)}>
            {label && <p className={styles.label}>{label}</p>}
            <h3 className={styles.captionTitle}>{title}</h3>
          </li>
        ))}
      </ol>
      <ol ref={texts} className={styles.growingTexts} data-own-motion data-all={all}>
        {items.map(({ title, body, lead }, i) => (
          <li key={title} {...state(i)}><TwoTone className={styles.body} text={body} lead={lead} /></li>
        ))}
      </ol>
      {line && <p {...partOf(styles.below, all ? 1 : 0, 1)}>{line}</p>}
    </>
  )
}

// One route comes with each part that goes into the case, each on its own side of the computer.
// In the step after the last one the company name comes to the middle, and the closing line below.
const SIDES = ['top', 'right', 'bottom', 'left']

function Around({ subtitle, routes, closing, from, step }) {
  const all = step >= from + routes.length
  return (
    <div className={styles.around} data-own-motion>
      <ul>
        {routes.map(({ anchor, text }, i) => {
          const [name, what] = text.split(' \u00b7 ')
          return (
            <li key={anchor} data-side={SIDES[i]} data-now={all || step === from + i} {...partOf(styles.route, step, from + i)}>
              <p className={styles.label}>{`0${i + 1}`}</p>
              <h3 className={styles.routeName}>{name}</h3>
              <p className={styles.routeWhat}>{what}</p>
            </li>
          )
        })}
      </ul>
      <div {...partOf(styles.centre, all ? 1 : 0, 1)}>
        <p className={styles.company}>MindPROS</p>
        <p className={styles.label}>{subtitle}</p>
      </div>
      <p {...partOf(styles.below, all ? 1 : 0, 1)}>{closing}</p>
    </div>
  )
}

export const KINDS = { hero: Hero, opening: Opening, support: Support, caption: Caption, growing: Growing, around: Around }
