import BuiltAroundOutcome from './sections/BuiltAroundOutcome'
import BusinessCapabilities from './sections/BusinessCapabilities'
import CompanyStatistics from './sections/CompanyStatistics'
import Hero from './sections/Hero'
import ServicesOverview from './sections/ServicesOverview'

export default function HomePage() {
  return (
    <div className="flex flex-col">
      <div className="flex flex-col">
        <Hero />
        <BuiltAroundOutcome />
        <ServicesOverview />
        <CompanyStatistics />
        <BusinessCapabilities />
      </div>
    </div>
  )
}
