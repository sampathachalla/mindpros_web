// P04-C05 · AI Product Capabilities (LCG05). Public copy and the four live
// labels, word for word from LCG05.md S05. Not approved yet (owner decision
// 3): development shows it as a draft and visitors see none of it.
import { PRODUCTS } from '../../products'

export const content = {
  approved: false,
  eyebrow: 'AI AS A PRODUCT CAPABILITY',
  headline: 'Build the assistant around the work.',
  lead: 'Offer AI bots as focused, governed products: grounded on approved information, connected to defined workflows, measured against a business outcome, and designed with human escalation.',
  cta: 'Explore an AI use case',
  capabilities: [
    { id: 'AI01', block: 'P04-C05-B01', label: 'Approved information' },
    { id: 'AI02', block: 'P04-C05-B02', label: 'Defined workflows' },
    { id: 'AI03', block: 'P04-C05-B03', label: 'Measurable outcomes' },
    { id: 'AI04', block: 'P04-C05-B04', label: 'Human oversight' },
  ],
  products: PRODUCTS,
}
