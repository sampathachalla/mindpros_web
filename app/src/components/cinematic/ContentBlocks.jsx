// Renders a component's editable content.js blocks as semantic HTML.
// Returns nothing while a component has no approved copy.
export default function ContentBlocks({ blocks = [] }) {
  if (!blocks.length) return null
  return (
    <div className="relative mx-auto max-w-3xl px-6 py-16 text-slate-100">
      {blocks.map((block, i) => {
        const key = block.id ?? i
        if (block.type === 'heading') return <h2 key={key} className="font-display text-3xl font-semibold tracking-tight">{block.text}</h2>
        if (block.type === 'list') {
          return (
            <ul key={key} className="mt-4 list-disc space-y-1 pl-5 text-slate-300">
              {(block.items ?? []).map((item) => <li key={item}>{item}</li>)}
            </ul>
          )
        }
        return <p key={key} className="mt-4 text-lg leading-relaxed text-slate-300">{block.text}</p>
      })}
    </div>
  )
}
