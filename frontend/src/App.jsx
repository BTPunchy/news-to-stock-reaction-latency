import { useEffect, useState } from 'react'
import './App.css'

const dateFormat = new Intl.DateTimeFormat('en-US', {
  dateStyle: 'medium', timeStyle: 'short', timeZone: 'America/New_York',
})
const listDateFormat = new Intl.DateTimeFormat('en-US', {
  month: 'short', day: 'numeric', timeZone: 'America/New_York',
})

function publicationDate(value) {
  return value ? dateFormat.format(new Date(value)) + ' ET' : ''
}

function sourceLink(value) {
  try {
    const url = new URL(value)
    return ['https:', 'http:'].includes(url.protocol) ? url.href : null
  } catch {
    return null
  }
}

function Article({ article }) {
  const [expanded, setExpanded] = useState(false)
  const url = sourceLink(article.url)
  const summary = article.summary?.trim().replace(/\s+/g, ' ')
  const excerpt = summary?.length > 240
    ? summary.slice(0, 240).replace(/\s+\S*$/, '') + '…'
    : summary
  return (
    <article className="article" id="selected-article">
      <header>
        <p className="meta">{[article.source, publicationDate(article.published_at)].filter(Boolean).join(' · ')}</p>
        <h2>{article.headline}</h2>
        <div className="symbols">{article.symbols?.map(symbol => <span key={symbol}>{symbol}</span>)}</div>
      </header>
      {summary && <p className="summary" id="news-summary">{expanded ? summary : excerpt}</p>}
      <div className="article-links">
        {excerpt !== summary && (
          <button type="button" aria-expanded={expanded} aria-controls="news-summary"
            onClick={() => setExpanded(!expanded)}>
            {expanded ? 'Show less' : 'Read full summary'}
          </button>
        )}
        {url && <a href={url} target="_blank" rel="noreferrer">Original article</a>}
      </div>
      <section className="results" aria-label="Historical SOA">
        <h3>Historical SOA <span>Experiment A</span></h3>
        {article.prediction ? (
            <dl>
              <div><dt>Predicted</dt><dd>{article.prediction.predicted_soa.toFixed(3)}</dd></div>
              <div><dt>Observed</dt><dd>{article.prediction.observed_soa.toFixed(3)}</dd></div>
            </dl>
        ) : <p className="meta">No prediction available.</p>}
      </section>
    </article>
  )
}

function App() {
  const [search, setSearch] = useState('')
  const [request, setRequest] = useState({ q: '', offset: 0 })
  const [state, setState] = useState({ loading: true })
  const [selectedId, setSelectedId] = useState(null)

  useEffect(() => {
    const controller = new AbortController()
    const params = new URLSearchParams(request)
    fetch('/api/articles?' + params, { signal: controller.signal })
      .then(response => {
        if (!response.ok) throw new Error('Unable to load news.')
        return response.json()
      })
      .then(data => {
        if (!controller.signal.aborted) setState(data)
      })
      .catch(error => {
        if (error.name !== 'AbortError') setState({ error: 'Unable to load news. Check the connection and try again.' })
      })
    return () => controller.abort()
  }, [request])

  function loadPage(q, offset) {
    setSelectedId(null)
    setState({ loading: true })
    setRequest({ q, offset })
  }

  const articles = state.articles ?? []
  const selected = articles.find(article => article.article_id === selectedId) ?? articles[0]

  return (
    <>
      <main>
        <div className="intro">
          <h1>Market Latency</h1>
          <form onSubmit={event => { event.preventDefault(); loadPage(search.trim(), 0) }}>
            <div className="search">
              <input aria-label="Search news headlines" type="search" value={search} maxLength={160}
                placeholder="Search headlines" onChange={event => setSearch(event.target.value)} />
              <button type="submit">Search</button>
            </div>
          </form>
        </div>
        {state.loading && <p role="status">Loading news…</p>}
        {state.error && <div role="alert"><p>{state.error}</p><button onClick={() => loadPage(request.q, request.offset)}>Retry</button></div>}
        {state.articles && articles.length === 0 && <p role="status">No matching articles.</p>}
        {selected && (
          <div className="layout">
            <Article key={selected.article_id} article={selected} />
            <section className="news">
              <h2>News articles</h2>
              <ul>
                {articles.map(article => (
                  <li key={article.article_id}>
                    <button type="button" aria-pressed={article.article_id === selected.article_id}
                      onClick={() => {
                        setSelectedId(article.article_id)
                        if (window.matchMedia('(max-width: 760px)').matches) {
                          window.scrollTo(0, 0)
                        }
                      }}>
                      <strong>{article.headline}</strong>
                      <span>{[article.symbols?.[0], article.published_at && listDateFormat.format(new Date(article.published_at))].filter(Boolean).join(' · ')}</span>
                    </button>
                  </li>
                ))}
              </ul>
              <nav className="pagination" aria-label="News pages">
                <button disabled={request.offset === 0} onClick={() => loadPage(request.q, request.offset - 12)}>Previous</button>
                <button disabled={!state.has_more} onClick={() => loadPage(request.q, request.offset + 12)}>Next</button>
              </nav>
            </section>
          </div>
        )}
      </main>
    </>
  )
}

export default App
