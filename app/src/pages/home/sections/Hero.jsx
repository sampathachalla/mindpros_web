import { useContext } from 'react'
import { Link } from 'react-router-dom'
import { HeadingLevelContext } from '../../../components/PageHeading'

const focusRing =
  'focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-4 focus-visible:outline-sky-300'

// Hero: two boxes. The left box (half the screen width) holds the intro copy;
// the right box is an empty stage for the visual.
export default function Hero() {
  const pageLevel = useContext(HeadingLevelContext)
  const TitleTag = pageLevel === 2 ? 'h3' : 'h2'
  const titleId = 'section-1.1-title'

  return (
    // Negative margins cancel <main>'s px-6 py-12 lg:px-12 2xl:px-20 so the
    // boxes run full-bleed and the left one is exactly 50% of the screen.
    <section
      id="section-1.1"
      aria-labelledby={titleId}
      className="hero-section -mx-6 -mt-12 grid min-h-[min(100svh,52rem)] md:grid-cols-2 lg:-mx-12 2xl:-mx-20"
    >
      <div className="hero-box-left flex flex-col justify-center border border-slate-700 bg-gradient-to-br from-[#06112b] to-[#0b2147] px-6 py-16 sm:px-12 lg:px-16 xl:px-24">
        <p className="text-xs font-semibold uppercase tracking-[0.18em] text-sky-300 sm:text-sm">
          MindPROS Inc. — Enterprise + Public Sector
        </p>

        <TitleTag
          id={titleId}
          className="mt-6 text-5xl font-bold leading-[1.02] tracking-tight text-white sm:text-6xl xl:text-7xl"
        >
          Technology that <span className="block text-sky-300">earns its place.</span>
        </TitleTag>

        <p className="mt-8 max-w-2xl text-lg font-semibold leading-snug text-white sm:text-2xl">
          Build the team, system, or infrastructure your mission requires — without adding
          unnecessary complexity.
        </p>

        <p className="mt-5 max-w-2xl text-base leading-relaxed text-slate-300 sm:text-lg">
          MindPROS brings talent, product engineering, AI, program delivery, and data-center
          operations together under one accountable partner.
        </p>

        <div className="mt-10 flex flex-wrap gap-4">
          <Link
            to={{ pathname: '/', hash: '#section-2' }}
            className={`inline-flex items-center gap-4 rounded-lg bg-sky-400 px-6 py-4 font-semibold text-slate-950 transition-colors hover:bg-sky-300 ${focusRing}`}
          >
            Explore capabilities
            <span aria-hidden="true">↗</span>
          </Link>
          <Link
            to={{ pathname: '/', hash: '#section-9' }}
            className={`inline-flex items-center gap-4 rounded-lg border border-slate-500 bg-slate-800/50 px-6 py-4 font-semibold text-white transition-colors hover:border-slate-300 hover:bg-slate-800 ${focusRing}`}
          >
            Discuss a project
            <span aria-hidden="true">→</span>
          </Link>
        </div>
      </div>

      <div
        className="hero-box-right min-h-80 border border-slate-700 bg-slate-900/60"
        aria-hidden="true"
      />
    </section>
  )
}
