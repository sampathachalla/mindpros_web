import ContactHero from './sections/ContactHero'
import ContactRoutes from './sections/ContactRoutes'
import FirstMessage from './sections/FirstMessage'
import InquiryForm from './sections/InquiryForm'
import OfficeGlobe from './sections/OfficeGlobe'
import '../products/products.css'
import './contact.css'

export default function ContactPage() {
  return (
    <div className="contact-page">
      <ContactHero />
      <ContactRoutes />
      <FirstMessage />
      <InquiryForm />
      <OfficeGlobe />
    </div>
  )
}
