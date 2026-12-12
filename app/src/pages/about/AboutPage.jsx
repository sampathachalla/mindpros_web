import AboutHero from './sections/AboutHero'
import AboutProof from './sections/AboutProof'
import AboutTrust from './sections/AboutTrust'
import OperatingIdea from './sections/OperatingIdea'
import useAboutMode from './useAboutMode'
import './about.css'

export default function AboutPage() {
  const mode = useAboutMode()

  return (
    <div
      className="about-page"
      data-mode={mode}
      data-motion={mode === 'reduced' ? 'reduced' : 'ready'}
    >
      <AboutHero reduced={mode === 'reduced'} />
      <OperatingIdea mode={mode} />
      <AboutProof />
      <AboutTrust />
    </div>
  )
}
