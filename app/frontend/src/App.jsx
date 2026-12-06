import { useRef, useState } from 'react'
import { predict } from './api'

const EXAMPLE = `2026-01-01 10:00:00 INFO starting block transfer
2026-01-01 10:00:01 INFO block received
2026-01-01 10:00:02 INFO transfer complete`

export default function App() {
  const [text, setText] = useState(EXAMPLE)
  const [result, setResult] = useState(null)
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)
  const fileInput = useRef(null)

  async function handleSubmit(event) {
    event.preventDefault()
    setLoading(true)
    setError('')
    setResult(null)

    const lines = text
      .split(/\r?\n/)
      .map((line) => line.trim())
      .filter(Boolean)

    if (!lines.length) {
      setError('Add at least one log line.')
      setLoading(false)
      return
    }

    try {
      setResult(await predict(lines))
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  function handleFile(event) {
    const file = event.target.files?.[0]
    if (!file) return

    const reader = new FileReader()
    reader.onload = () => setText(String(reader.result ?? ''))
    reader.readAsText(file)
    event.target.value = ''
  }

  return (
    <main className="page">
      <section className="hero">
        <p className="eyebrow">Log analysis</p>
        <h1>Log Anomaly Console</h1>
        <p className="lede">
          Paste a batch of HDFS-style log lines or load a log file. The API scores
          the batch and explains the verdict.
        </p>
      </section>

      <section className="panel" aria-labelledby="input-title">
        <div className="panel__header">
          <h2 id="input-title">Log input</h2>
          <div className="actions">
            <input
              ref={fileInput}
              type="file"
              accept=".log,.txt,text/plain"
              onChange={handleFile}
              hidden
            />
            <button
              type="button"
              className="button button--ghost"
              onClick={() => fileInput.current?.click()}
            >
              Load file
            </button>
          </div>
        </div>

        <form onSubmit={handleSubmit}>
          <label className="sr-only" htmlFor="logs">
            Log lines
          </label>
          <textarea
            id="logs"
            value={text}
            onChange={(event) => setText(event.target.value)}
            placeholder="Paste log lines here..."
            spellCheck="false"
          />
          <div className="form__footer">
            <span className="hint">One log line per row. Blank rows are ignored.</span>
            <button className="button" type="submit" disabled={loading}>
              {loading ? 'Analyzing...' : 'Analyze batch'}
            </button>
          </div>
        </form>
      </section>

      {error && (
        <p className="error" role="alert">
          {error}
        </p>
      )}

      {result && (
        <section
          className={`result ${result.is_anomaly ? 'result--alert' : 'result--ok'}`}
          aria-live="polite"
        >
          <div className="result__header">
            <div>
              <p className="eyebrow">Verdict</p>
              <h2>{result.is_anomaly ? 'Anomaly' : 'Normal'}</h2>
            </div>
            <div className="score" aria-label={`Anomaly score ${result.score}`}>
              {Math.round(result.score * 100)}
              <span>%</span>
            </div>
          </div>

          <ul className="reasons">
            {result.reasons.map((reason) => (
              <li key={reason}>{reason}</li>
            ))}
          </ul>

          <p className="meta">Scored by {result.model}</p>
        </section>
      )}

      <footer className="footer">
        <p>
          Heuristic baseline. Replace the scorer in the backend with a trained model
          when one is available.
        </p>
      </footer>
    </main>
  )
}
