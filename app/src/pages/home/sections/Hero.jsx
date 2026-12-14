import { useContext } from 'react'
import { HeadingLevelContext } from '../../../components/PageHeading'
import { HERO_SCENES } from './hero/heroScenes'

const INTRO = HERO_SCENES[0]

// Hero is being rebuilt from scratch: one box holding the heading.
export default function Hero() {
  const pageLevel = useContext(HeadingLevelContext)
  const TitleTag = pageLevel === 2 ? 'h3' : 'h2'
  const titleId = 'section-1.1-title'

  return (
    <section id="section-1.1" aria-labelledby={titleId} className="py-6">
      <div className="flex min-h-[min(80svh,44rem)] flex-col justify-center gap-4 rounded-2xl border border-slate-700 bg-slate-900/60 px-6 py-12 sm:px-12 lg:px-16">
        <p className="text-xs font-semibold uppercase tracking-[0.22em] text-sky-300">
          {INTRO.kicker}
        </p>
        <TitleTag
          id={titleId}
          className="max-w-3xl text-4xl font-bold leading-tight tracking-tight text-slate-50 sm:text-5xl"
        >
          {INTRO.title}
        </TitleTag>
        <p className="max-w-md text-base leading-relaxed text-slate-300">{INTRO.body}</p>
      </div>
    </section>
  )
}
