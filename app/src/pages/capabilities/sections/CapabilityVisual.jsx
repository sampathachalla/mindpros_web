function Nodes({ points, live = false }) {
  return points.map(([cx, cy], index) => (
    <circle
      key={`${cx}-${cy}-${index}`}
      className={`cap-node${live ? ' is-live' : ''}`}
      cx={cx}
      cy={cy}
      r="7"
    />
  ))
}

function Links({ paths, live = false }) {
  return paths.map((d, index) => (
    <path key={d + index} className={`cap-link cap-flow${live ? ' is-live' : ''}`} d={d} />
  ))
}

export default function CapabilityVisual({ visual, active }) {
  const live = Boolean(active)

  if (visual === 'talent') {
    return (
      <div className="cap-visual" data-active={live ? 'true' : 'false'} aria-hidden="true">
        <svg viewBox="0 0 320 160" role="presentation">
          <Links
            live={live}
            paths={['M70 80 L160 42', 'M160 42 L250 80', 'M70 80 L160 118', 'M160 118 L250 80', 'M160 42 L160 118']}
          />
          <Nodes live={live} points={[[70, 80], [160, 42], [250, 80], [160, 118], [160, 80]]} />
        </svg>
      </div>
    )
  }

  if (visual === 'product') {
    return (
      <div className="cap-visual" data-active={live ? 'true' : 'false'} aria-hidden="true">
        <svg viewBox="0 0 320 160" role="presentation">
          <rect className="cap-node" x={live ? 46 : 28} y={live ? 48 : 28} width="70" height="46" rx="4" />
          <rect className="cap-node" x={live ? 126 : 148} y={live ? 48 : 36} width="70" height="46" rx="4" />
          <rect className="cap-node" x={live ? 86 : 92} y={live ? 102 : 112} width="70" height="36" rx="4" />
          <rect className="cap-node" x={live ? 206 : 214} y={live ? 86 : 98} width="58" height="42" rx="4" />
          <Links live={live} paths={live ? ['M116 71 H126', 'M161 94 V102', 'M196 71 H220'] : ['M98 51 H148', 'M127 74 V112']} />
        </svg>
      </div>
    )
  }

  if (visual === 'ai') {
    return (
      <div className="cap-visual" data-active={live ? 'true' : 'false'} aria-hidden="true">
        <svg viewBox="0 0 320 160" role="presentation">
          <Links
            live={live}
            paths={['M48 40 C90 40 110 80 160 80', 'M48 120 C90 120 110 80 160 80', 'M160 80 C210 80 230 40 272 40', 'M160 80 C210 80 230 120 272 120']}
          />
          <Nodes live={live} points={[[48, 40], [48, 120], [160, 80], [272, 40], [272, 120]]} />
          {live ? <circle className="cap-pulse" cx="160" cy="80" r="3.5" /> : null}
        </svg>
      </div>
    )
  }

  if (visual === 'program') {
    return (
      <div className="cap-visual" data-active={live ? 'true' : 'false'} aria-hidden="true">
        <svg viewBox="0 0 320 160" role="presentation">
          <Links live={live} paths={['M42 80 H278', 'M92 80 V46 H148', 'M168 80 V114 H228']} />
          <Nodes live={live} points={[[42, 80], [92, 80], [148, 46], [168, 80], [228, 114], [278, 80]]} />
        </svg>
      </div>
    )
  }

  if (visual === 'datacenter') {
    return (
      <div className="cap-visual" data-active={live ? 'true' : 'false'} aria-hidden="true">
        <svg viewBox="0 0 320 160" role="presentation">
          <rect className="cap-node" x="54" y="28" width="212" height="28" rx="3" />
          <rect className="cap-node" x="54" y="66" width="212" height="28" rx="3" />
          <rect className="cap-node" x="54" y="104" width="212" height="28" rx="3" />
          <Links live={live} paths={['M78 42 H242', 'M78 80 H242', 'M78 118 H242']} />
          {live ? (
            <>
              <circle className="cap-pulse" cx="120" cy="42" r="3" />
              <circle className="cap-pulse" cx="168" cy="80" r="3" />
              <circle className="cap-pulse" cx="210" cy="118" r="3" />
            </>
          ) : null}
        </svg>
      </div>
    )
  }

  return (
    <div className="cap-visual" data-active={live ? 'true' : 'false'} aria-hidden="true">
      <svg viewBox="0 0 320 160" role="presentation">
        <rect className="cap-node" x="128" y="22" width="64" height="28" rx="3" />
        <rect className="cap-node" x="46" y="108" width="58" height="28" rx="3" />
        <rect className="cap-node" x="131" y="108" width="58" height="28" rx="3" />
        <rect className="cap-node" x="216" y="108" width="58" height="28" rx="3" />
        <Links
          live={live}
          paths={['M160 50 V78 H75 V108', 'M160 78 V108', 'M160 78 H245 V108']}
        />
      </svg>
    </div>
  )
}
