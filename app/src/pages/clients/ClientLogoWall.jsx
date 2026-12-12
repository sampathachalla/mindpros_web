import { CLIENT_LOGOS } from './clientLogos'
import { CLIENT_LOGO_WALL } from './clientsContent'

const half = Math.ceil(CLIENT_LOGOS.length / 2)
const MARQUEE_ROWS = [
  { id: 'forward', logos: CLIENT_LOGOS.slice(0, half) },
  { id: 'reverse', logos: CLIENT_LOGOS.slice(half) },
]

function titleWords(text, accent) {
  const accentStart = accent ? text.lastIndexOf(accent) : -1
  let offset = 0

  return text.split(' ').map((word) => {
    const start = text.indexOf(word, offset)
    offset = start + word.length
    return { word, accent: accentStart !== -1 && start >= accentStart }
  })
}

function MarqueeRow({ logos, reverse }) {
  return (
    <div className={`clients-marquee${reverse ? ' is-reverse' : ''}`}>
      <div className="clients-marquee-track">
        {[0, 1].map((copy) => (
          <ul key={copy} className="clients-marquee-copy">
            {logos.map((logo) => (
              <li key={`${copy}-${logo.id}`} className="clients-logo-tile">
                <img src={logo.src} alt="" loading="lazy" decoding="async" />
              </li>
            ))}
          </ul>
        ))}
      </div>
    </div>
  )
}

export default function ClientLogoWall({ Heading }) {
  const { id, listId, label, title, accent, note, listLink } = CLIENT_LOGO_WALL
  const words = titleWords(title, accent)

  return (
    <section id={id} className="clients-wall" aria-labelledby={`${id}-title`}>
      <div className="clients-wall-grid" aria-hidden="true" />

      <div className="clients-wall-inner">
        <header className="clients-wall-intro">
          <p className="clients-label">{label}</p>
          <Heading id={`${id}-title`} className="clients-wall-title">
            {words.map(({ word, accent: isAccent }, index) => (
              <span key={`${word}-${index}`}>
                <span
                  className={`clients-wall-word${isAccent ? ' clients-accent' : ''}`}
                  style={{ '--i': index }}
                >
                  {word}
                </span>
                {index < words.length - 1 ? ' ' : null}
              </span>
            ))}
          </Heading>
          <p className="clients-note">{note}</p>
          <a className="clients-action" href={`#${listId}`}>
            {listLink}
          </a>
        </header>

        <div className="clients-marquees" aria-hidden="true">
          {MARQUEE_ROWS.map((row, index) => (
            <MarqueeRow key={row.id} logos={row.logos} reverse={index === 1} />
          ))}
        </div>

        <div className="clients-wall-stage">
          <ul id={listId} className="clients-wall-list" aria-label="Clients">
            {CLIENT_LOGOS.map((logo) => (
              <li key={logo.id} className="clients-logo-tile">
                <img src={logo.src} alt={logo.name} loading="lazy" decoding="async" />
              </li>
            ))}
          </ul>
        </div>
      </div>
    </section>
  )
}
