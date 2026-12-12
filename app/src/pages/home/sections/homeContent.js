import { OUTCOME_CARDS } from './outcomeContent'

export const HOME_SERVICES = [
  'Staff augmentation',
  'Product development',
  'AI systems',
  'Project management',
  'Data centers',
  'Government contract management',
]

const CAPABILITY_SOURCES = [
  'capacity',
  'delivery',
  'automation',
  'control',
  'resilience',
  'public-sector',
]

export const HOME_CAPABILITIES = HOME_SERVICES.map((name, index) => {
  const source = OUTCOME_CARDS.find((card) => card.id === CAPABILITY_SOURCES[index])
  return {
    name,
    number: String(index + 1).padStart(2, '0'),
    title: source.title,
    description: source.description,
  }
})

export const HOME_STATS = [
  { value: 14, suffix: '+', label: 'Years Industry Experience' },
  { value: 100, suffix: '+', label: 'Active Enterprise Clients' },
  { value: 100, suffix: '+', label: 'Organizations Supported' },
]
