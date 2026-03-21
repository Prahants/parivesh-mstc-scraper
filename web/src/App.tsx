import { useEffect, useMemo, useState } from 'react'
import type { MiningOpportunity } from './types'
import './App.css'

function displayHeading(projectName: string): string {
  return projectName.replace(/\s*\n\s*Read More\s*$/i, '').trim()
}

export default function App() {
  const [items, setItems] = useState<MiningOpportunity[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [navOpen, setNavOpen] = useState(false)
  const [lastUpdated, setLastUpdated] = useState<string | null>(null)

  useEffect(() => {
    let cancelled = false
    const loadData = async (initialLoad = false) => {
      try {
        if (initialLoad) setLoading(true)
        const res = await fetch('/opportunities.json')
        if (!res.ok) throw new Error(`HTTP ${res.status}`)
        const data = (await res.json()) as MiningOpportunity[]
        if (!cancelled) {
          setItems(Array.isArray(data) ? data : [])
          setLastUpdated(new Date().toLocaleTimeString())
          setError(null)
        }
      } catch (e) {
        if (!cancelled)
          setError(e instanceof Error ? e.message : 'Failed to load data')
      } finally {
        if (!cancelled && initialLoad) setLoading(false)
      }
    }

    void loadData(true)
    const intervalId = window.setInterval(() => {
      void loadData(false)
    }, 2 * 60 * 1000)

    return () => {
      cancelled = true
      window.clearInterval(intervalId)
    }
  }, [])

  const uniqueCompanies = useMemo(() => {
    return new Set(items.map((i) => i.company_name)).size
  }, [items])

  const scrollToNews = () => {
    document.getElementById('news')?.scrollIntoView({ behavior: 'smooth' })
    setNavOpen(false)
  }

  return (
    <div className="shell">
      <header className="top-nav">
        <a href="#top" className="brand">
          <span className="brand-mark" aria-hidden="true">
            E
          </span>
          <span className="brand-name">Earth</span>
        </a>

        <nav
          className={`nav-pill ${navOpen ? 'nav-pill--open' : ''}`}
          aria-label="Primary"
        >
          <a href="#news" onClick={() => setNavOpen(false)}>
            Models
          </a>
          <a href="#mission" onClick={() => setNavOpen(false)}>
            Our Mission
          </a>
          <a href="#news" onClick={() => setNavOpen(false)}>
            Projects
          </a>
          <a href="#news" onClick={() => setNavOpen(false)}>
            Insights
          </a>
          <a href="#contact" onClick={() => setNavOpen(false)}>
            Contact
          </a>
        </nav>

        <div className="nav-actions">
          <button type="button" className="btn btn-quote" onClick={scrollToNews}>
            Get a Quote
          </button>
          <button
            type="button"
            className="btn-icon"
            aria-label={navOpen ? 'Close menu' : 'Open menu'}
            aria-expanded={navOpen}
            onClick={() => setNavOpen((o) => !o)}
          >
            <span className="hamburger" data-open={navOpen} />
          </button>
        </div>
      </header>

      <main id="top">
        <section className="hero" aria-labelledby="hero-title">
          <div className="hero-inner">
            <div className="hero-copy">
              <h1 id="hero-title" className="hero-title">
                Powering the Future of Smart Industrial Mining Across the Globe
              </h1>
              <p className="hero-lede">
                We deliver innovative mining and industrial intelligence built on
                safety, efficiency, and global expertise—curated signals from live
                sources so your team moves first.
              </p>
              <div className="hero-ctas">
                <button
                  type="button"
                  className="btn btn-primary"
                  onClick={scrollToNews}
                >
                  Get a Free Quote
                </button>
                <button
                  type="button"
                  className="btn btn-ghost"
                  onClick={scrollToNews}
                >
                  Explore Projects
                </button>
              </div>
            </div>

            <aside className="hero-card" aria-label="Capabilities">
              <div className="hero-card-top">
                <ul>
                  <li>Crushing, Screening</li>
                  <li>Inspection</li>
                  <li>Conveying Systems</li>
                </ul>
              </div>
              <div
                className="hero-card-visual"
                role="img"
                aria-label="Aerial view of industrial site"
              />
              <span className="hero-card-connector" aria-hidden="true" />
            </aside>
          </div>

          <a href="#news" className="scroll-badge" aria-label="Scroll to news">
            <svg className="scroll-ring" viewBox="0 0 100 100" aria-hidden="true">
              <defs>
                <path
                  id="scrollCircle"
                  d="M 50,50 m -37,0 a 37,37 0 1,1 74,0 a 37,37 0 1,1 -74,0"
                />
              </defs>
              <text className="scroll-ring-text">
                <textPath href="#scrollCircle" startOffset="0%">
                  GET IN TOUCH · GET IN TOUCH ·{' '}
                </textPath>
              </text>
            </svg>
            <span className="scroll-arrow" aria-hidden="true">
              ↓
            </span>
          </a>
        </section>

        <section className="stats" aria-label="Key metrics">
          <div className="stats-inner">
            <div className="stat">
              <span className="stat-num">
                {items.length > 0 ? `${items.length}+` : '—'}
              </span>
              <span className="stat-label">Live signals</span>
            </div>
            <div className="stat">
              <span className="stat-num">
                {uniqueCompanies > 0 ? `${uniqueCompanies}` : '—'}
              </span>
              <span className="stat-label">Tracked operators</span>
            </div>
            <div className="stat">
              <span className="stat-num">85%</span>
              <span className="stat-label">Efficiency focus</span>
            </div>
            <div className="stat">
              <span className="stat-num">90%</span>
              <span className="stat-label">Safety compliance</span>
            </div>
          </div>
        </section>

        <section id="mission" className="mission">
          <div className="mission-inner">
            <h2>Our mission</h2>
            <p>
              Surface actionable mining and industrial opportunities from
              environmental clearances, auctions, and company announcements—then
              present them in a format your sales and strategy teams can trust.
            </p>
          </div>
        </section>

        <section id="news" className="news" aria-labelledby="news-title">
          <div className="news-inner">
            <div className="news-head">
              <h2 id="news-title">Latest intelligence</h2>
              <p className="news-sub">
                Headlines from your pipeline; each card opens the original
                source.
              </p>
              {lastUpdated ? (
                <p className="news-sub">Auto refresh every 2 min · Updated at {lastUpdated}</p>
              ) : null}
            </div>

            {loading && <p className="news-status">Loading signals…</p>}
            {error && (
              <p className="news-status news-status--error" role="alert">
                {error}
              </p>
            )}

            {!loading && !error && (
              <ul className="opportunity-list">
                {items.map((row, i) => (
                  <li key={`${row.source}-${i}`} className="opportunity-card">
                    <a
                      className="opportunity-heading"
                      href={row.source}
                      target="_blank"
                      rel="noopener noreferrer"
                    >
                      {displayHeading(row.project_name)}
                    </a>
                    <dl className="opportunity-meta">
                      <div>
                        <dt>Company</dt>
                        <dd>{row.company_name}</dd>
                      </div>
                      <div>
                        <dt>Date</dt>
                        <dd>{row.date}</dd>
                      </div>
                      <div>
                        <dt>Status</dt>
                        <dd>{row.status}</dd>
                      </div>
                      <div>
                        <dt>Type</dt>
                        <dd>{row.project_type}</dd>
                      </div>
                      {row.mineral_type ? (
                        <div>
                          <dt>Mineral</dt>
                          <dd>{row.mineral_type}</dd>
                        </div>
                      ) : null}
                      <div>
                        <dt>Location</dt>
                        <dd>
                          {row.location}
                          {row.state ? ` · ${row.state}` : ''}
                        </dd>
                      </div>
                    </dl>
                  </li>
                ))}
              </ul>
            )}
          </div>
        </section>

        <footer id="contact" className="footer">
          <a >
            <strong>Earth</strong> · Mining intelligence dashboard · Data from{' '}
            <p>Pekkabo</p>
          </a>
        </footer>
      </main>
    </div>
  )
}
