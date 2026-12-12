import CapabilitiesPage from '../pages/capabilities/CapabilitiesPage'
import GovernmentPage from '../pages/government/GovernmentPage'
import ProductsPage from '../pages/products/ProductsPage'
import ClientsPage from '../pages/clients/ClientsPage'
import AboutPage from '../pages/about/AboutPage'
import CareersPage from '../pages/careers/CareersPage'
import InsightsPage from '../pages/insights/InsightsPage'
import ContactPage from '../pages/contact/ContactPage'
import LandingPage from '../pages/landing/LandingPage'

export const siteRoutes = [
  { path: '/', label: 'Home', Component: LandingPage, section: 'section-1' },
  { path: '/capabilities', label: 'Capabilities', Component: CapabilitiesPage, section: 'section-2' },
  { path: '/government', label: 'Government', Component: GovernmentPage, section: 'section-3' },
  { path: '/products', label: 'Products', Component: ProductsPage, section: 'section-4' },
  { path: '/clients', label: 'Clients', Component: ClientsPage, section: 'section-5' },
  { path: '/about', label: 'About', Component: AboutPage, section: 'section-6' },
  { path: '/careers', label: 'Careers', Component: CareersPage, section: 'section-7' },
  { path: '/insights', label: 'Insights', Component: InsightsPage, section: 'section-8' },
  { path: '/contact', label: 'Contact', Component: ContactPage, section: 'section-9' },
  { path: '/landing', label: 'Landing', Component: LandingPage, showInNav: false },
]
