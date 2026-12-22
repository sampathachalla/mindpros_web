import { Link } from 'react-router-dom'

const focusRing =
  'rounded-sm focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-sky-300'

const companyLinks = [
  { label: 'About Us', section: 'section-6' },
  { label: 'Capabilities', section: 'section-2' },
  { label: 'Government', section: 'section-3' },
  { label: 'Products', section: 'section-4' },
  { label: 'Clients', section: 'section-5' },
  { label: 'Careers', section: 'section-7' },
  { label: 'Insights', section: 'section-8' },
  { label: 'Training' },
  { label: 'Technology' },
  { label: 'Certifications' },
  { label: 'Contact Us', section: 'section-9' },
]

const headquarters = ['21 Governors Ct, Suite 180,', 'Baltimore, MD 21244', 'USA']

const otherAddresses = [
  ['301 N Main St, Suite 2200,', 'Baton Rouge, LA 70825 USA'],
  ['1501 Main St, Suite 501,', 'Columbia, SC 29201 USA'],
  ['100 King Street West, Suite 6600,', 'Toronto, Canada'],
  ['1020 Bouvier Street, Suite 400,', 'Quebec City, Canada'],
]

function scrollToTop() {
  const reduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches
  window.scrollTo({ top: 0, behavior: reduced ? 'auto' : 'smooth' })
}

export default function SiteFooter() {
  return (
    <footer className="relative mt-auto bg-[#071433] text-slate-100">
      <div className="grid gap-10 px-6 pt-14 pb-8 lg:px-12 2xl:px-20 sm:grid-cols-2 lg:grid-cols-[1.4fr_0.8fr_1fr_1.2fr]">
        <div className="flex flex-col gap-4">
          <Link
            to={{ pathname: '/', hash: '#section-1' }}
            className={`w-fit leading-none ${focusRing}`}
            aria-label="MindPROS home"
          >
            <span className="block text-2xl font-bold tracking-tight">
              Mind<span className="text-sky-400">PROS</span>
            </span>
            <span className="mt-1 block text-[0.55rem] font-semibold tracking-[0.2em] text-slate-300">
              THE PROFESSIONAL MINDS
            </span>
          </Link>
          <p className="max-w-xs leading-relaxed text-slate-200">
            MindPROS Inc. - Technology delivery for enterprise and government.
          </p>
          <ul className="flex flex-col gap-1 text-sm">
            <li>
              <a href="tel:+14107755999" className={`text-sky-400 underline hover:text-sky-300 ${focusRing}`}>
                +1 (410) 775-5999
              </a>
            </li>
            <li>
              <a href="mailto:info@mind-pros.com" className={`text-sky-400 underline hover:text-sky-300 ${focusRing}`}>
                info@mind-pros.com
              </a>
            </li>
          </ul>
        </div>

        <nav aria-labelledby="footer-company-title">
          <h2 id="footer-company-title" className="text-sm font-semibold">
            Company
          </h2>
          <ul className="mt-4 flex flex-col gap-2 text-sm text-slate-200">
            {companyLinks.map(({ label, section }) => (
              <li key={label}>
                {section ? (
                  <Link
                    to={{ pathname: '/', hash: `#${section}` }}
                    className={`hover:text-sky-300 ${focusRing}`}
                  >
                    {label}
                  </Link>
                ) : (
                  <span>{label}</span>
                )}
              </li>
            ))}
          </ul>
        </nav>

        <div>
          <h2 className="text-sm font-semibold">Contact</h2>
          <address className="mt-4 text-sm leading-relaxed text-slate-200 not-italic">
            <p>Corporate Headquarters</p>
            <p className="mt-3">
              {headquarters.map((line) => (
                <span key={line} className="block">
                  {line}
                </span>
              ))}
            </p>
          </address>
        </div>

        <div>
          <h2 className="text-sm font-semibold">Other Address</h2>
          <ul className="mt-4 flex flex-col gap-3 text-sm leading-relaxed text-slate-200">
            {otherAddresses.map((lines) => (
              <li key={lines[0]}>
                <address className="not-italic">
                  {lines.map((line) => (
                    <span key={line} className="block">
                      {line}
                    </span>
                  ))}
                </address>
              </li>
            ))}
          </ul>
        </div>
      </div>

      <div className="flex flex-wrap items-center justify-between gap-4 pt-4 pr-20 pb-8 pl-6 text-sm lg:pl-12 2xl:pl-20">
        <p>© 2026 MindPROS. All Rights Reserved</p>
        <ul className="flex gap-5 text-sky-400">
          <li>Security</li>
          <li>Privacy</li>
        </ul>
      </div>

      <button
        type="button"
        onClick={scrollToTop}
        aria-label="Back to top"
        className={`absolute right-4 bottom-4 grid h-11 w-11 place-items-center rounded-md bg-gradient-to-b from-sky-500 to-blue-700 text-white shadow-lg shadow-sky-900/40 transition-transform hover:-translate-y-0.5 motion-reduce:transition-none ${focusRing}`}
      >
        <svg viewBox="0 0 24 24" className="h-4 w-4" aria-hidden="true" focusable="false">
          <path d="M6 15 L12 9 L18 15" fill="none" stroke="currentColor" strokeWidth="2.2" strokeLinecap="round" strokeLinejoin="round" />
        </svg>
      </button>
    </footer>
  )
}
