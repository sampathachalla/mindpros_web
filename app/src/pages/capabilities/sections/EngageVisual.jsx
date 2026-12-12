const SCATTERED = [
  [48, 36],
  [92, 118],
  [150, 28],
  [188, 96],
  [246, 44],
  [274, 126],
]

const CLUSTERED = [
  [118, 58],
  [146, 46],
  [174, 60],
  [132, 92],
  [162, 98],
  [190, 86],
]

const COORDINATED = [
  [70, 80],
  [126, 46],
  [126, 114],
  [194, 46],
  [194, 114],
  [250, 80],
]

function pointsForStage(stage) {
  if (stage <= 0) return SCATTERED
  if (stage === 1) return CLUSTERED
  return COORDINATED
}

export default function EngageVisual({ stage }) {
  const points = pointsForStage(stage)
  const connected = stage >= 1
  const active = stage >= 2
  const [focusX, focusY] = stage === 0 ? [160, 80] : [160, 80]

  return (
    <div className="cap-engage-visual" data-stage={stage} aria-hidden="true">
      <svg viewBox="0 0 320 180" role="presentation">
        {stage === 0 ? (
          <circle className="cap-node is-live" cx={focusX} cy={focusY} r="16" />
        ) : null}
        {connected
          ? points.slice(0, -1).map((point, index) => {
              const next = points[index + 1]
              return (
                <path
                  key={`link-${index}`}
                  className={`cap-link cap-flow${active ? ' is-live' : ''}`}
                  d={`M${point[0]} ${point[1]} L${next[0]} ${next[1]}`}
                />
              )
            })
          : null}
        {stage >= 1 ? (
          <path
            className={`cap-link cap-flow${active ? ' is-live' : ''}`}
            d={`M${points[0][0]} ${points[0][1]} L${points[points.length - 1][0]} ${points[points.length - 1][1]}`}
          />
        ) : null}
        {points.map(([cx, cy], index) => (
          <circle
            key={`node-${index}`}
            className={`cap-node${connected || index === 2 ? ' is-live' : ''}`}
            cx={cx}
            cy={cy}
            r="8"
          />
        ))}
        {active
          ? points.map(([cx, cy], index) => (
              <circle key={`pulse-${index}`} className="cap-pulse" cx={cx} cy={cy} r="2.6" />
            ))
          : null}
      </svg>
    </div>
  )
}
