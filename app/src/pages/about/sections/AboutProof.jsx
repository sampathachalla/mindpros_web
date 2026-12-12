import { ABOUT_STATS } from '../aboutContent'

export default function AboutProof() {
  return (
    <section id="section-6.3" className="about-proof" aria-label="Company proof">
      <dl className="about-stats">
        {ABOUT_STATS.map((stat) => (
          <div key={stat.label} className="about-stat">
            <dt className="about-stat-label">{stat.label}</dt>
            <dd className="about-stat-value">
              {stat.value}
              {stat.suffix}
            </dd>
          </div>
        ))}
      </dl>
    </section>
  )
}
