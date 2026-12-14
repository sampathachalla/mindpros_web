import { useEffect } from 'react'
import { ScrollTrigger } from 'gsap/ScrollTrigger'
import { HeadingLevelContext } from '../../components/PageHeading'
import HomePage from '../home/HomePage'
import CapabilitiesPage from '../capabilities/CapabilitiesPage'
import GovernmentPage from '../government/GovernmentPage'
import ProductsPage from '../products/ProductsPage'
import ClientsPage from '../clients/ClientsPage'
import AboutPage from '../about/AboutPage'
import CareersPage from '../careers/CareersPage'
import InsightsPage from '../insights/InsightsPage'
import ContactPage from '../contact/ContactPage'

const landingSections = [
  { id: 'section-1', label: 'Section 1', Page: HomePage },
  { id: 'section-2', label: 'Section 2', Page: CapabilitiesPage },
  { id: 'section-3', label: 'Section 3', Page: GovernmentPage },
  { id: 'section-4', label: 'Section 4', Page: ProductsPage },
  { id: 'section-5', label: 'Section 5', Page: ClientsPage },
  { id: 'section-6', label: 'Section 6', Page: AboutPage },
  { id: 'section-7', label: 'Section 7', Page: CareersPage },
  { id: 'section-8', label: 'Section 8', Page: InsightsPage },
  { id: 'section-9', label: 'Section 9', Page: ContactPage },
]

// Each page owns its scroll pins. When several stack on one page, GSAP must
// measure them top to bottom, or a pin is positioned without the spacing of
// the pins above it. A trigger recreated later (e.g. a page switching motion
// mode on resize) lands at the end of GSAP's list, so re-sort before each refresh.
function useOrderedScrollTriggers() {
  useEffect(() => {
    const sortTriggers = () => ScrollTrigger.sort()
    ScrollTrigger.addEventListener('refreshInit', sortTriggers)

    let cancelled = false
    const frame = window.requestAnimationFrame(() => ScrollTrigger.refresh())
    document.fonts?.ready.then(() => {
      if (!cancelled) ScrollTrigger.refresh()
    })

    return () => {
      cancelled = true
      window.cancelAnimationFrame(frame)
      ScrollTrigger.removeEventListener('refreshInit', sortTriggers)
    }
  }, [])
}

export default function LandingPage() {
  useOrderedScrollTriggers()

  return (
    <HeadingLevelContext.Provider value={2}>
      <div className="flex flex-col">
        {landingSections.map(({ id, Page }) => (
          <section key={id} id={id}>
            <Page />
          </section>
        ))}
      </div>
    </HeadingLevelContext.Provider>
  )
}
