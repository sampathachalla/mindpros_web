// PHASE00 · The navigation on the opening desk picture. A link moves the camera
// in to the device that stands for the section and goes on into its scenes
// (DeskZoom.jsx). Opened in a new tab, it leads to the section's own address.
import { useId, useState } from 'react'
import { Link } from 'react-router-dom'
import logo from '../../assets/mindpros-logo.svg'
import { LINKS } from './deskLinks'
import styles from './deskNav.module.css'

// `lit` is the device under the cursor, or the one whose pictures are on their way.
export default function DeskNav({ shown, lit, onSelect }) {
  const [open, setOpen] = useState(false)
  const menuId = useId()
  const marked = LINKS.some(({ item }) => item && item === lit) ? lit : undefined // else Home

  const select = (event, item) => {
    if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return
    event.preventDefault()
    setOpen(false)
    if (item) onSelect(item, event.currentTarget)
  }

  return (
    <header className={styles.header} data-shown={shown} onKeyDown={(event) => { if (event.key === 'Escape') setOpen(false) }}>
      <Link to="/" className={styles.logo} aria-label="MindPROS home" onClick={(event) => select(event)}>
        <img src={logo} alt="" width="920" height="340" />
      </Link>
      <button type="button" className={styles.toggle} aria-expanded={open} aria-controls={menuId} onClick={() => setOpen(!open)}>
        {open ? 'Close' : 'Menu'}
      </button>
      <nav id={menuId} className={styles.nav} data-open={open} aria-label="Main navigation">
        <ul>
          {LINKS.map(({ label, path, item }) => (
            <li key={label}>
              <Link to={path} className={styles.link} aria-current={item ? undefined : 'page'} data-lit={item === marked} onClick={(event) => select(event, item)}>
                {label}
              </Link>
            </li>
          ))}
        </ul>
      </nav>
    </header>
  )
}
