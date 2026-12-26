// LCG06 · "View All Clients": all of them, grouped by sector.
import { useEffect, useRef } from 'react'
import { getLenis } from '../../../core/scrolling/LenisProvider'
import { COLORS, labelOf, SECTORS } from '../story/film'
import ClientList from './ClientList'
import styles from './clients.module.css'

export default function AllClients({ open, onClose }) {
  const ref = useRef(null)

  useEffect(() => {
    if (!open) return undefined
    const dialog = ref.current
    dialog.showModal()
    getLenis()?.stop()
    return () => {
      dialog.close()
      getLenis()?.start()
    }
  }, [open])

  return (
    <dialog
      ref={ref}
      className={styles.all}
      aria-label="All clients"
      data-lenis-prevent
      onCancel={(e) => { e.preventDefault(); onClose() }}
      onClick={(e) => { if (e.target === e.currentTarget) onClose() }}
    >
      {open && (
        <div className={styles.sheet}>
          <button type="button" className={styles.button} onClick={onClose}>Close</button>
          {SECTORS.map((sector) => (
            <section key={sector}>
              <h3 style={{ color: COLORS[sector] }}>{labelOf(sector)}</h3>
              <ClientList sector={sector} />
            </section>
          ))}
        </div>
      )}
    </dialog>
  )
}
