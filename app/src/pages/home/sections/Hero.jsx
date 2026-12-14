import { useContext } from 'react'
import { HeadingLevelContext } from '../../../components/PageHeading'

// Hero is being rebuilt from scratch: a placeholder box labelled "Hero Section".
export default function Hero() {
  const pageLevel = useContext(HeadingLevelContext)
  const TitleTag = pageLevel === 2 ? 'h3' : 'h2'
  const titleId = 'section-1.1-title'

  return (
    // The box is the hero section itself. Negative margins cancel <main>'s
    // px-6 py-12 lg:px-12 2xl:px-20 so it runs full-bleed.
    <section
      id="section-1.1"
      aria-labelledby={titleId}
      className="hero-section -mx-6 -mt-12 flex min-h-[min(80svh,44rem)] items-center justify-center border border-slate-700 bg-slate-900/60 lg:-mx-12 2xl:-mx-20"
    >
      <TitleTag
        id={titleId}
        className="text-4xl font-bold tracking-tight text-slate-50 sm:text-5xl"
      >
        Hero Section
      </TitleTag>
    </section>
  )
}
