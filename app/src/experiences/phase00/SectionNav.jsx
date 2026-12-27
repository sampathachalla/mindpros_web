// PHASE00 · The navigation inside the other desk items, the same as inside the PC
// (PcNav.jsx): the topics of the section on screen in story order, the current one blue.
import { useLayoutEffect, useState } from 'react'
import { createPortal } from 'react-dom'
import { CONTRACT_URL } from '../LCG07-Government/group.config'
import { CONTRACT_LABEL } from '../LCG07-Government/ui/Controls'
import * as interior from '../LCG03-Capabilities/story/clock'
import * as clients from '../LCG06-Clients/story/clock'
import * as government from '../LCG07-Government/story/clock'
import * as people from '../LCG08-People/story/clock'
import * as connectivity from '../LCG09-Connectivity/story/clock'
import { showChannels, showForm, showPresence } from '../LCG09-Connectivity/story/ways'
import { pageWay, startOf, storyWay, travelTo } from './jump'
import SectionSteps from './SectionSteps'
import styles from './pcNav.module.css'

// topics: [name, scene, share of its scroll at which its text can be read, what plays by itself from there,
// story seconds played on the way there if not the usual ones].
// Name null: the start of the section, without a link of its own. LCG05 is an
// ordinary page (share null): its parts are found by where they stand on the page.
// until: the scene, and the share of it, with which the way out begins. link: [name, address] of a page elsewhere, after the topics.
// way: how the scenes between two topics are played on the way from one to the other.
const SECTIONS = [
  {
    name: 'Capabilities',
    way: storyWay(interior),
    topics: [['Capabilities', 'P03-C01', 0.13], ['Six capabilities', 'P03-C02', 0.036], ['Staffing', 'P10-C01', 0.13], ['Models', 'P10-C02', 0.104], ['Process', 'P10-C03', 0.091]],
    until: ['TR_LCG03_to_LCG04', 0],
  },
  {
    name: 'AI & Technology',
    way: storyWay(interior),
    topics: [['Insights', 'P07-C01', 0.13], ['Perspectives', 'P07-C02', 0.083], ['AI services', 'P11-C01', 0.13], ['Use cases', 'P11-C02', 0.104], ['Delivery', 'P11-C03', 0.091]],
    until: ['TR_LCG04_to_LCG05', 0],
  },
  {
    name: 'Products',
    way: pageWay,
    topics: [[null, 'P04-C01', null], ['Solutions', 'P04-C03', null], ['Our products', 'P04-C02', null], ['AI capability', 'P04-C05', null]],
    until: ['LCG06-ENTER', 0],
  },
  {
    name: 'Clients',
    way: storyWay(clients),
    topics: [[null, 'P06-C01', 0.845], ['Company figures', 'P02-C03', 0.198], ['Delivery', 'P06-C03', 0.253], ['Industries', 'P06-C02', 0.115], ['Our clients', 'P06-C04', 0.364]],
    until: ['TR_LCG06_to_LCG07', 0],
  },
  {
    name: 'Government',
    way: storyWay(government),
    topics: [[null, 'P05-C01', 0.415], ['Contract', 'P05-C02', 0.278], ['Credentials', 'P05-C03', 0.351], ['Delivery', 'P05-C04', 0.122]],
    link: [CONTRACT_LABEL, CONTRACT_URL],
    until: ['TR_LCG07_to_LCG08', 0],
  },
  {
    name: 'Careers',
    way: storyWay(people),
    topics: [['Careers', 'P08-C01', 0.8], ['Talent network', 'P08-C02', 0.393]],
    until: ['TR_LCG08_to_LCG09', 0],
  },
  {
    name: 'Contact Us',
    way: storyWay(connectivity),
    topics: [['Contact', 'P09-C01', 0.86], ['Global presence', 'P09-C05', 0.028, showPresence], ['Contact channels', 'P09-C02', 0, showChannels], ['Inquiry guidance', 'P09-C03', 0.772, null, 0.94], ['Contact form', 'P09-C04', 0, showForm]],
    until: ['P09-C04', 0.7],
  },
]

const topOf = ([, scene, share]) => startOf(scene, share === null ? null : 0)

// The scene of the topic on screen; null outside these sections.
function read() {
  if (window.scrollY < window.innerHeight) return null // the desk: also while the page is still finding its lengths
  const y = window.scrollY + 2
  const section = SECTIONS.find(({ topics, until }) => y >= topOf(topics[0]) && y < startOf(...until))
  return section?.topics.findLast((topic) => y >= topOf(topic))?.[1] ?? null
}

export default function SectionNav() {
  const [now, setNow] = useState(null)

  useLayoutEffect(() => {
    const update = () => setNow(read())
    update()
    window.addEventListener('scroll', update, { passive: true })
    window.addEventListener('resize', update)
    return () => {
      window.removeEventListener('scroll', update)
      window.removeEventListener('resize', update)
    }
  }, [])

  return createPortal(
    SECTIONS.map(({ name, topics, link, way }) => (
      <header key={name} className={styles.header} data-shown={topics.some(([, scene]) => scene === now)}>
        <nav aria-label={`Inside ${name}`}>
          <ul className={styles.list}>
            {topics.map(([label, scene, share, then, last], i) => label && (
              <li key={scene} className={styles.item} style={{ '--i': i }}>
                <button type="button" className={styles.link} data-lit={scene === now} aria-current={scene === now ? 'true' : undefined} onClick={() => travelTo(way, scene, share, then, last)}>
                  {label}
                </button>
              </li>
            ))}
            {link && (
              <li className={styles.item} style={{ '--i': topics.length }}>
                <a className={styles.link} href={link[1]} target="_blank" rel="noopener noreferrer">{link[0]}</a>
              </li>
            )}
          </ul>
        </nav>
        <SectionSteps name={name} from={topics.length + (link ? 1 : 0)} />
      </header>
    )),
    document.body,
  )
}
