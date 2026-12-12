import { CLIENT_LOGOS } from '../clients/clientLogos'
import { HOME_STATS } from '../home/sections/homeContent'

export const ABOUT_HERO = {
  label: 'ABOUT MINDPROS',
  title: 'Accountable technology delivery, across the work.',
  body: 'Founded in January 2013, MindPROS brings together technical talent, product engineering, AI-enabled systems, project leadership, infrastructure operations, and public-sector contract delivery for organizations that need clarity from requirement through operation.',
}

export const ABOUT_OPERATING = {
  label: 'THE OPERATING IDEA',
  title: 'Connect the people, system, and program.',
  body: 'Technology work often crosses organizational boundaries. MindPROS is structured to reduce the gaps between staffing, solution design, implementation, governance, and ongoing support.',
}

export const ABOUT_PRINCIPLES = [
  {
    id: 'clarity',
    index: '01',
    kicker: 'CLARITY',
    title: 'Define the result',
    body: 'Translate the request into a shared outcome, an accountable owner, and visible measures of progress.',
  },
  {
    id: 'fit',
    index: '02',
    kicker: 'FIT',
    title: 'Use the right delivery model',
    body: 'Apply an individual specialist, an integrated team, or a managed program according to the need.',
  },
  {
    id: 'continuity',
    index: '03',
    kicker: 'CONTINUITY',
    title: 'Stay through operation',
    body: 'Carry context from planning into implementation, knowledge transfer, support, and improvement.',
  },
]

export const ABOUT_TRUST = {
  label: 'TRUSTED BY ORGANIZATIONS',
  title: 'Experience across enterprise and public-sector environments.',
  note: 'Organizations shown reflect client and delivery relationships presented on the existing MindPROS website.',
}

export const ABOUT_STATS = HOME_STATS
export const ABOUT_LOGOS = CLIENT_LOGOS

export const PRINCIPLE_COUNT = ABOUT_PRINCIPLES.length

export function litCountFromProgress(progress) {
  const clamped = Math.max(0, Math.min(1, progress))
  if (clamped >= 1) return PRINCIPLE_COUNT
  return Math.min(PRINCIPLE_COUNT, 1 + Math.floor(clamped * PRINCIPLE_COUNT))
}
