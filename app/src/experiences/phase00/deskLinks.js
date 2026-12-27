// PHASE00 · The sections of the site and the desk object that stands for each. The
// navigation (DeskNav.jsx) and the titles over the objects (DeskZoom.jsx) use these names.
export const LINKS = [
  { label: 'Home', path: '/' },
  { label: 'About Us', path: '/about', item: 'pc' },
  { label: 'Capabilities', path: '/capabilities', item: 'codex' },
  { label: 'AI & Technology', path: '/insights', item: 'spark' },
  { label: 'Products', path: '/products', item: 'monitor-main' },
  { label: 'Clients', path: '/clients', item: 'router' },
  { label: 'Government', path: '/government', item: 'monitor-left' },
  { label: 'Careers', path: '/careers', item: 'webcam' },
  { label: 'Contact Us', path: '/contact', item: 'keyboard' },
]

export const titleOf = (id) => LINKS.find(({ item }) => item === id)?.label
