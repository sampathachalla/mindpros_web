// LCG05 · Products & Innovation. The whole group in its registered order:
// P04-C01 → P04-C03 → P04-C02 (with P04-C04 on its stage) → P04-C05.
import ProductsIntroduction from './components/P04-C01-ProductsIntroduction'
import FiveProductShowcase from './components/P04-C02-FiveProductShowcase'
import SolutionCategories from './components/P04-C03-SolutionCategories'
import AIProductCapabilities from './components/P04-C05-AIProductCapabilities'

export default function LCG05Products() {
  return (
    <div data-lcg-id="LCG05" style={{ background: 'var(--page-dark)' }}>
      <ProductsIntroduction />
      <SolutionCategories />
      <FiveProductShowcase />
      <AIProductCapabilities />
    </div>
  )
}
