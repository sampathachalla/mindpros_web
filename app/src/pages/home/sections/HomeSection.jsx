import { useContext } from 'react'
import { HeadingLevelContext } from '../../../components/PageHeading'

export default function HomeSection({ id, name, children, className = '', ref, ...sectionProps }) {
  const pageLevel = useContext(HeadingLevelContext)
  const Title = pageLevel === 2 ? 'h3' : 'h2'
  const titleId = `${id}-title`

  return (
    <section
      ref={ref}
      id={id}
      aria-labelledby={titleId}
      className={`border border-slate-800 bg-slate-900 px-6 py-8 md:px-8 md:py-10 ${className}`.trim()}
      {...sectionProps}
    >
      <Title
        id={titleId}
        className="text-4xl font-semibold tracking-tight md:text-5xl"
      >
        {name}
      </Title>
      {children ? <div className="mt-8">{children}</div> : null}
    </section>
  )
}
