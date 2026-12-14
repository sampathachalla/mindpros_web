import { useContext } from 'react'
import { HeadingLevelContext } from '../../../components/PageHeading'

// Hero is being rebuilt from scratch: a placeholder box labelled "Hero Section".
export default function Hero() {
  const pageLevel = useContext(HeadingLevelContext)
  const TitleTag = pageLevel === 2 ? 'h3' : 'h2'
  const titleId = 'section-1.1-title'

  return (
    // Negative margins cancel <main>'s px-6 py-12 lg:px-12 2xl:px-20 so the box is full-bleed.
    <section id="section-1.1" aria-labelledby={titleId} className="-mx-6 -mt-12 lg:-mx-12 2xl:-mx-20">
      <div className="flex min-h-[min(80svh,44rem)] items-center justify-center border border-slate-700 bg-slate-900/60">
        <TitleTag
          id={titleId}
          className="text-4xl font-bold tracking-tight text-slate-50 sm:text-5xl"
        >
          Hero Section
        </TitleTag>
      </div>
    </section>
  )
}
