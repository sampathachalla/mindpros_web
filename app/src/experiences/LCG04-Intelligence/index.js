// LCG04 · Intelligence: inside the DGX Spark, and the AI side of the workshop. It
// plays on the stage of LCG03 (InteriorStage), because both share that workshop.
import * as Insights from './components/P07-C01-InsightsIntroduction'
import * as Perspectives from './components/P07-C02-TechnologyPerspectives'
import * as AIIntroduction from './components/P11-C01-AIServicesIntroduction'
import * as AIUseCases from './components/P11-C02-AIUseCases'
import * as AIProcess from './components/P11-C03-AIDeliveryProcess'
import * as Leave from './transitions/TR_LCG04_to_LCG05'

// `anchor` is the target of the Insights menu link; it lands where the heading can be read.
export const intelligence = { id: 'LCG04', anchor: 'section-8', land: 5.2, name: 'Insights and AI services', scenes: [Insights, Perspectives, AIIntroduction, AIUseCases, AIProcess, Leave] }
