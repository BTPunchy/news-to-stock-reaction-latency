export const experiments = ['A', 'B', 'C', 'D']

function formatScore(value) {
  return Number.isFinite(value) ? value.toFixed(3) : 'Unavailable'
}

function SoaChart({ rows }) {
  const scores = rows.flatMap(row => [row.predicted, row.actual]).filter(Number.isFinite)
  if (!scores.length) return <p className="meta">No historical SOA values for this article.</p>

  const min = Math.min(0, ...scores)
  const max = Math.max(1, ...scores)
  const position = value => 100 * (value - min) / (max - min)
  const origin = position(0)

  return (
    <figure className="soa-chart" aria-label="SOA by experiment">
      <figcaption><strong>SOA by experiment</strong><span>Ground truth</span><span>Predicted</span></figcaption>
      {rows.map(row => (
        <div className="soa-group" key={row.name}>
          <strong>{row.name}</strong>
          <div className="soa-tracks">
            {[['actual', row.actual], ['predicted', row.predicted]].map(([kind, score]) => (
              <div className="soa-track" key={kind}>
                {Number.isFinite(score) && <span className={kind} style={{
                  left: Math.min(origin, position(score)) + '%',
                  width: Math.abs(position(score) - origin) + '%',
                }} />}
              </div>
            ))}
          </div>
        </div>
      ))}
      <div className="soa-axis" aria-hidden="true">
        {[0, .25, .5, .75, 1].map(fraction => (
          <span key={fraction}>{Number((min + fraction * (max - min)).toFixed(2))}</span>
        ))}
      </div>
    </figure>
  )
}

export function ExperimentResults({ article, names }) {
  const rows = names.map(name => {
    const prediction = article.experiments?.[name]
    return {
      name,
      actual: prediction?.observed_soa ?? article.observed_soa,
      predicted: prediction?.predicted_soa,
    }
  })

  return (
    <>
      <dl className="feature-values">
        <div><dt>Sentiment score (polarity)</dt><dd>{formatScore(article.sentiment_score)}</dd></div>
        <div><dt>{article.news_weight_label ?? 'News weight'}</dt><dd>{formatScore(article.news_weight)}</dd></div>
      </dl>
      <SoaChart rows={rows} />
      <div className="experiment-table-wrap">
        <table className="experiment-table">
          <thead><tr><th>Experiment</th><th>Ground truth</th><th>Predicted SOA</th><th>Absolute error</th></tr></thead>
          <tbody>
            {rows.map(row => (
              <tr key={row.name}>
                <th scope="row">{row.name}</th>
                <td>{formatScore(row.actual)}</td>
                <td>{formatScore(row.predicted)}</td>
                <td>{formatScore(Number.isFinite(row.actual) ? Math.abs(row.predicted - row.actual) : null)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </>
  )
}
