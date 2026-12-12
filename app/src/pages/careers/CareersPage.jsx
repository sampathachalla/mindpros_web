import { useContext } from 'react'
import { useLocation } from 'react-router-dom'
import { HeadingLevelContext } from '../../components/PageHeading'
import CareersConnect from './sections/CareersConnect'
import CareersExpertise from './sections/CareersExpertise'
import CareersForm from './sections/CareersForm'
import CareersHero from './sections/CareersHero'
import CareersValues from './sections/CareersValues'
import './careers.css'

function headingTag(level) {
  return `h${Math.min(6, Math.max(1, level))}`
}

export default function CareersPage() {
  const pageLevel = useContext(HeadingLevelContext)
  const { pathname } = useLocation()
  const standalone = pathname === '/careers'
  const Title = headingTag(pageLevel)
  const Heading = headingTag(pageLevel + 1)
  const ItemHeading = headingTag(pageLevel + 2)

  return (
    <div className={`careers-page${standalone ? ' is-standalone' : ''}`}>
      <CareersHero Title={Title} />
      <CareersConnect Heading={Heading} />
      <CareersExpertise Heading={Heading} ItemHeading={ItemHeading} />
      <CareersValues Heading={Heading} ItemHeading={ItemHeading} />
      <CareersForm Heading={Heading} />
    </div>
  )
}
