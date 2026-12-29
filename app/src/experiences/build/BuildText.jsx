// BUILD · The texts over the films. Each kind has the same order: label, title, one
// paragraph. The first words of a paragraph are bright and the rest is quiet.
import Arrow from '../../components/Arrow'
import { jumpTo } from '../phase00/jump'
import { CONTACT } from './contact'
import { arriveAt, SCENES } from './story'
import styles from './build.module.css'

const CAPABILITIES = SCENES.find(({ id }) => id === 'P06-C05')

const joined = (lines) => (Array.isArray(lines) ? lines.join(' ') : lines)

function TwoTone({ text, lead = '', className }) {
  const split = text.startsWith(lead) ? lead.length : 0
  return <p className={className}>{split > 0 && <strong>{text.slice(0, split)}</strong>}{text.slice(split)}</p>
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

function Hero({ eyebrow, headline, lead, actions, blue }) {
  return (
    <>
      <p className={styles.label}>{eyebrow}</p>
      <h1 className={styles.hero}><Title text={joined(headline)} blue={blue} /></h1>
      <p className={styles.lead}>{lead}</p>
      <div className={styles.actions}>
        <Action {...actions[0]} onClick={() => jumpTo('P06-C05', arriveAt(CAPABILITIES))} />
        <Action {...actions[1]} href={CONTACT} />
      </div>
    </>
  )
}

function Opening({ eyebrow, headline, text, lead, actions, blue }) {
  return (
    <>
      {eyebrow && <p className={styles.label}>{eyebrow}</p>}
      <h2 className={styles.title}><Title text={joined(headline)} blue={blue} /></h2>
      {text && <TwoTone className={styles.body} text={text} lead={lead} />}
      {actions && <div className={styles.actions}>{actions.map((action) => <Action key={action.label} {...action} primary href={CONTACT} />)}</div>}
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

const Paragraph = ({ text, lead }) => <TwoTone className={styles.statement} text={text} lead={lead} />

// 'lit' areas of the chip are on: their words are blue.
function Company({ eyebrow, headline, paragraph, lit, blue }) {
  const areas = paragraph.filter(({ area }) => area)
  return (
    <>
      <p className={styles.label}>{eyebrow}</p>
      <h2 className={styles.title}><Title text={joined(headline)} blue={blue} /></h2>
      <p className={styles.body}>
        {paragraph.map((part, i) => {
          if (part.mark) return <strong key={i}>{part.text}</strong>
          if (part.area) return <span key={i} className={styles.area} data-lit={areas.indexOf(part) < lit}>{part.text}</span>
          return part.text
        })}
      </p>
    </>
  )
}

// One route lights up with each part that goes onto the board; at the end all four.
function Routes({ section, title, subtitle, routes, closing, step, blue }) {
  const all = step > routes.length
  return (
    <>
      <p className={styles.label}>{section}</p>
      <h2 className={styles.title}><Title text={title} blue={blue} /></h2>
      <p className={styles.lead}>{subtitle}</p>
      <ul className={styles.routes}>
        {routes.map(({ anchor, text }, i) => <li key={anchor} className={styles.route} data-lit={all || step === i + 1}>{text}</li>)}
      </ul>
      <p className={styles.closing} data-lit={all}>{closing}</p>
    </>
  )
}

export const KINDS = { hero: Hero, opening: Opening, caption: Caption, paragraph: Paragraph, company: Company, routes: Routes }
