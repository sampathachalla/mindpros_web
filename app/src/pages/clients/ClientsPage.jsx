import { useContext, useRef } from 'react'
import { Link, useLocation } from 'react-router-dom'
import { HeadingLevelContext } from '../../components/PageHeading'
import ClientLogoWall from './ClientLogoWall'
import ClientsStage from './ClientsStage'
import {
  CLIENT_CHAPTERS,
  CONTACT_TARGET,
} from './clientsContent'
import useClientsStory from './useClientsStory'
import './clients.css'

function headingTag(level) {
  return `h${Math.min(6, Math.max(1, level))}`
}

function AccentTitle({ text, accent }) {
  if (!accent) return text
  const index = text.lastIndexOf(accent)
  if (index === -1) return text
  return (
    <>
      {text.slice(0, index)}
      <span className="clients-accent">{accent}</span>
      {text.slice(index + accent.length)}
    </>
  )
}

function ChapterItems({ items, columns, ItemTitle }) {
  if (!items?.length) return null

  return (
    <div className={`clients-items clients-items-${columns}`}>
      {items.map((item) => (
        <article key={item.id} className="clients-item">
          {item.index ? (
            <p className="clients-index">
              <span>{item.index}</span>
              {item.kicker ? <span>{item.kicker}</span> : null}
            </p>
          ) : null}
          <ItemTitle className="clients-item-title">{item.title}</ItemTitle>
          <p className="clients-item-body">{item.body}</p>
        </article>
      ))}
    </div>
  )
}

export default function ClientsPage() {
  const pageLevel = useContext(HeadingLevelContext)
  const { pathname } = useLocation()
  const standalone = pathname === '/clients'
  const pinRef = useRef(null)
  const chapterRefs = useRef([])
  const {
    mode,
    activeChapter,
    goToChapter,
    progressRef,
    requestFrame,
    near,
  } = useClientsStory({ pinRef, chapterRefs })

  const showStage = mode === 'cinematic' && near
  const Title = headingTag(pageLevel)
  const ChapterTitle = headingTag(pageLevel + 1)
  const ItemTitle = headingTag(pageLevel + 2)

  const onChapterClick = (event, index) => {
    if (
      event.metaKey
      || event.ctrlKey
      || event.shiftKey
      || event.altKey
      || event.button !== 0
    ) {
      return
    }
    event.preventDefault()
    goToChapter(index)
  }

  return (
    <div
      className={`clients-page${standalone ? ' is-standalone' : ''}`}
      data-mode={mode}
      data-stage={showStage ? 'live' : 'off'}
    >
      <div className="clients-pin" ref={pinRef}>
        <div className="clients-atmosphere" aria-hidden="true" />
        <div className="clients-stage" aria-hidden="true">
          {showStage ? (
            <ClientsStage progressRef={progressRef} requestFrame={requestFrame} />
          ) : null}
        </div>

        <nav className="clients-nav" aria-label="Client chapters">
          {CLIENT_CHAPTERS.map((chapter, index) => (
            <a
              key={chapter.id}
              href={`#${chapter.id}`}
              aria-current={index === activeChapter ? 'true' : undefined}
              onClick={(event) => onChapterClick(event, index)}
            >
              {chapter.label}
            </a>
          ))}
        </nav>

        <div className="clients-chapters">
          {CLIENT_CHAPTERS.map((chapter, index) => {
            const TitleTag = index === 0 ? Title : ChapterTitle
            const shell = chapter.layout === 'split' ? 'clients-split' : 'clients-stack'

            return (
              <section
                key={chapter.id}
                id={chapter.id}
                data-chapter={index}
                data-layout={chapter.layout}
                aria-labelledby={`${chapter.id}-title`}
                ref={(node) => {
                  chapterRefs.current[index] = node
                }}
                className={index === activeChapter ? 'clients-chapter is-active' : 'clients-chapter'}
              >
                <div className="clients-chapter-inner">
                  <div className={shell}>
                    <div className="clients-intro">
                      <p className="clients-label">{chapter.label}</p>
                      <TitleTag id={`${chapter.id}-title`} tabIndex={-1} className="clients-title">
                        <AccentTitle text={chapter.title} accent={chapter.accent} />
                      </TitleTag>
                      {chapter.body ? <p className="clients-body">{chapter.body}</p> : null}
                      {chapter.note ? <p className="clients-note">{chapter.note}</p> : null}
                      {chapter.action ? (
                        <Link className="clients-action" to={CONTACT_TARGET}>
                          {chapter.action}
                        </Link>
                      ) : null}
                    </div>
                    <ChapterItems
                      items={chapter.items}
                      columns={chapter.columns ?? 1}
                      ItemTitle={ItemTitle}
                    />
                  </div>
                </div>
              </section>
            )
          })}
        </div>
      </div>

      <ClientLogoWall Heading={ChapterTitle} />
    </div>
  )
}
