// P05-C03 · Procurement credentials (LCG07). Copy from LCG07.md, section 8.
// Only the owner sets these to true. confirmed: the value may be shown to
// visitors. checked: its tag too ("Verified" needs the listing rechecked).
// Until then they appear on the development server only.
export const intro = {
  from: 42.9,
  to: 53,
  eyebrow: 'Company credentials',
  headline: ['Procurement details, ', 'clearly identified.'],
  body: 'Published identifiers are separated from details awaiting owner approval.',
}

export const credentials = [
  { object: 'doc', sheet: 'State contract', title: 'State contract', value: 'Texas DIR-CPO-5652', note: 'Official Texas DIR ITSAC listing.', tag: 'Verified', confirmed: true, checked: false },
  { object: 'hall', sheet: 'GSA Schedule', title: 'GSA Schedule', value: '47QTCA21D006N', note: 'SIN 54151S. Supplied company reference.', tag: 'Owner review', confirmed: false, checked: false },
  { object: 'card', sheet: 'DUNS', title: 'DUNS', value: '080027467', note: 'Company-provided identifier.', tag: 'Owner review', confirmed: false, checked: false },
  { object: 'people', sheet: 'Classification', title: 'Business classification', value: 'Minority-owned small business', note: 'Company-provided description.', tag: 'Owner review', confirmed: false, checked: false },
]
