import { useContext } from 'react'
import { HeadingLevelContext } from '../../../components/PageHeading'
import { HERO_SCENES } from './hero/heroScenes'

const INTRO = HERO_SCENES[0]

// Hero is being rebuilt from scratch: heading on the left, an empty stage box
// on the right where the new visual will go.
export default function Hero() {
  const pageLevel = useContext(HeadingLevelContext)
  const TitleTag = pageLevel === 2 ? 'h3' : 'h2'
  const titleId = 'section-1.1-title'

  return (
    <section
      id="section-1.1"
      aria-labelledby={titleId}
      className="grid min-h-[min(100svh,56rem)] items-center gap-10 py-6 md:grid-cols-[2fr_3fr]"
    >
      <div className="flex flex-col gap-4">
        <p className="text-xs font-semibold uppercase tracking-[0.22em] text-sky-300">
          {INTRO.kicker}
        </p>
        <TitleTag
          id={titleId}
          className="text-4xl font-bold leading-tight tracking-tight text-slate-50 sm:text-5xl"
        >
          {INTRO.title}
        </TitleTag>
        <p className="max-w-md text-base leading-relaxed text-slate-300">{INTRO.body}</p>
      </div>

      <div
        className="aspect-[4/3] w-full rounded-2xl border border-slate-700 bg-slate-900/60"
        aria-hidden="true"
      />
    </section>
  )
}
