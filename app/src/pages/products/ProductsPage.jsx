import AcceleratorStory from './sections/AcceleratorStory'
import AiCapability from './sections/AiCapability'
import ProductsHero from './sections/ProductsHero'
import ProductsOverview from './sections/ProductsOverview'
import ShapeSolutions from './sections/ShapeSolutions'
import './products.css'

export default function ProductsPage() {
  return (
    <div className="products-page">
      <ProductsHero />
      <ProductsOverview />
      <ShapeSolutions />
      <AcceleratorStory />
      <AiCapability />
    </div>
  )
}
