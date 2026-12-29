import React from 'react'
import { api } from './api.js'

const SHEET_URL = 'https://docs.google.com/spreadsheets/d/1UfgOmsfCLyeJc6TL1vlCsdK0erNCU3t-VrsXJIQRzKE/edit'

const Icons = {
  home: <path d="M3 10.5 12 3l9 7.5V20a1 1 0 0 1-1 1h-5v-6H9v6H4a1 1 0 0 1-1-1z" />,
  refresh: <path d="M20 11a8 8 0 1 0-2.3 5.7M20 4v7h-7" />,
  check: <path d="m5 12 4.5 4.5L19 7" />,
  list: <path d="M9 6h11M9 12h11M9 18h11M4 6h.01M4 12h.01M4 18h.01" />,
  calendar: <><rect x="3" y="5" width="18" height="16" rx="2" /><path d="M8 3v4M16 3v4M3 10h18" /></>,
  target: <><circle cx="12" cy="12" r="9" /><circle cx="12" cy="12" r="5" /><circle cx="12" cy="12" r="1.5" /></>,
  chart: <path d="M4 20V10M10 20V4M16 20v-7M22 20H2" />,
  habit: <><circle cx="12" cy="12" r="8" /><path d="M12 8v4l3 2" /></>,
  sparkle: <path d="m12 3 1.9 5.1L19 10l-5.1 1.9L12 17l-1.9-5.1L5 10l5.1-1.9L12 3ZM19 16l.8 2.2L22 19l-2.2.8L19 22l-.8-2.2L16 19l2.2-.8L19 16Z" />,
}

function Icon({ name, stroke = true }) {
  return (
    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.9" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
      {Icons[name]}
    </svg>
  )
}

function fmtDate(iso, withYear = false) {
  if (!iso) return ''
  const [y, m, d] = iso.split('-').map(Number)
  const dt = new Date(y, (m || 1) - 1, d || 1)
  const opts = withYear ? { day: 'numeric', month: 'short', year: 'numeric' } : { day: 'numeric', month: 'short' }
  return dt.toLocaleDateString('en-GB', opts)
}

function CalendarCard({ goals, milestones }) {
  const now = new Date()
  const year = now.getFullYear()
  const month = now.getMonth()
  const today = now.getDate()
  const todayIso = now.toLocaleDateString('sv-SE')
  const monthName = now.toLocaleDateString('en-US', { month: 'long', year: 'numeric' })
  const firstDow = new Date(year, month, 1).getDay()
  const daysInMonth = new Date(year, month + 1, 0).getDate()
  const pad = (n) => String(n).padStart(2, '0')
  const dueDates = new Set()
  for (const g of goals) if (g.due_date) dueDates.add(g.due_date)
  for (const m of milestones) if (m.due_date && m.status !== 'done') dueDates.add(m.due_date)
  const thisMonthPrefix = `${year}-${pad(month + 1)}`
  const thisMonthDue = [...dueDates].filter((d) => d.startsWith(thisMonthPrefix)).length
  const nextDue = [...dueDates].filter((d) => d >= todayIso).sort()[0]
  const cells = []
  for (let i = 0; i < firstDow; i++) cells.push(null)
  for (let d = 1; d <= daysInMonth; d++) cells.push(d)
  while (cells.length % 7 !== 0) cells.push(null)

  return (
    <div className="dash-card tone-cal">
      <div className="card-head"><Icon name="calendar" /><h2>Calendar</h2></div>
      <div className="cal-month">{monthName}</div>
      <div className="cal-grid">
        {['Su', 'Mo', 'Tu', 'We', 'Th', 'Fr', 'Sa'].map((d) => <span className="cal-dow" key={d}>{d}</span>)}
        {cells.map((d, i) => {
          if (!d) return <span key={`e${i}`} />
          const iso = `${year}-${pad(month + 1)}-${pad(d)}`
          const cls = ['cal-day', d === today ? 'today' : '', dueDates.has(iso) ? 'due' : ''].filter(Boolean).join(' ')
          return <span className={cls} key={iso}>{d}</span>
        })}
      </div>
      <div className="card-note">
        {thisMonthDue} {thisMonthDue === 1 ? 'item' : 'items'} due this month
        {nextDue && nextDue > `${thisMonthPrefix}-31` ? ` / next due ${fmtDate(nextDue, true)}` : ''}
      </div>
    </div>
  )
}

export default function Dashboard({ boot, onRefresh, onAction, onNav, onAddGoal, onCoach, preview }) {
  const goals = (boot.goals || []).filter((g) => g.status === 'active' || g.status === 'blocked')
  const done = (boot.goals || []).filter((g) => g.status === 'done')
  const milestones = (boot.milestones || []).slice().sort((a, b) => (a.status === 'done') - (b.status === 'done') || (a.due_date || '9999').localeCompare(b.due_date || '9999'))
  const checkins = boot.weeklyReview.checkins || []
  const plan = boot.dailyPlan
  const now = new Date()
  const hhmm = now.toLocaleTimeString('en-GB', { hour: '2-digit', minute: '2-digit' })
  const todayIso = now.toLocaleDateString('sv-SE')
  const last7 = Array.from({ length: 7 }, (_, i) => {
    const d = new Date(now)
    d.setDate(d.getDate() - (6 - i))
    return d.toLocaleDateString('sv-SE')
  })
  const checkinDates = new Set(checkins.map((c) => c.date))
  const last7Checkins = last7.filter((d) => checkinDates.has(d)).length
  const recoveryDates = new Set(
    (boot.weeklyReview.recovery || []).filter((r) => r.recovery).map((r) => r.date),
  )
  const last7Recovery = last7.filter((d) => recoveryDates.has(d)).length
  const focusBlock = String(plan.protected_focus || '').split(/[.;]/)[0].trim()
  const activeProgress = goals.length ? Math.round(goals.reduce((s, g) => s + Number(g.progress || 0), 0) / goals.length) : 0
  const dueSoon = (boot.weeklyReview.due_soon || []).length + (boot.weeklyReview.overdue || []).length

  return (
    <>
      <div className="field-bg" />
      <div className="field-wash" />
      <div className="clone-wrap">
        <div className="clone-top">
          <div className="clone-brand">
            <img src="/assets/happyhunterdigital_logo.jpg" alt="happyhunterdigital" />
            <span className="wordmark">happyhunter<span>digital</span></span>
          </div>
          <div className="clone-nav">
            <button className="clone-link active" type="button">Home Dashboard</button>
            <button className="clone-link" type="button" onClick={() => onNav('goals')}>Goals</button>
            <button className="clone-link" type="button" onClick={() => onNav('review')}>Review</button>
            <button className="clone-link" type="button" onClick={() => onNav('protocols')}>Protocols</button>
            <button className="clone-link accent" type="button" onClick={onAddGoal}>Add hard goal</button>
            <button className="clone-link" type="button" onClick={onCoach}>Coach</button>
          </div>
        </div>

        {preview && (
          <div className="preview-banner">
            <span>Sample preview. These goals are not saved to your Google Sheet.</span>
            <button className="clone-link" type="button" onClick={() => onNav('exit-preview')}>Use my real Sheet</button>
          </div>
        )}

        <div className="clone-eyebrow">happyhunterdigital / 2027 Goal Strategy</div>
        <h1 className="clone-hero"><span>Your Whole Life,</span><span>One System</span></h1>

        <section className="panel">
          <div className="panel-head">
            <div className="panel-title"><Icon name="home" /> Home Dashboard</div>
            <div className="panel-meta">
              <span>Last updated today &bull; {hhmm}</span>
              <button className="icon-btn" type="button" title="Refresh" aria-label="Refresh" onClick={onRefresh}><Icon name="refresh" /></button>
            </div>
          </div>

          <div className="cards">
            {/* 1. Task Tracker -> real milestones */}
            <div className="dash-card tone-task">
              <div className="card-head"><Icon name="list" /><h2>Task Tracker</h2></div>
              {milestones.length === 0 && (
                <div className="empty" style={{ fontSize: 13 }}>No milestones yet. Break a hard goal into stages.</div>
              )}
              {milestones.slice(0, 4).map((m) => (
                <div className={`task-row ${m.status === 'done' ? 'done' : ''}`} key={m.id}>
                  <button
                    className={`chk ${m.status === 'done' ? 'on' : ''}`}
                    type="button"
                    aria-label={`Toggle ${m.title}`}
                    disabled={preview}
                    onClick={() => onAction(() => api.completeMilestone(m.id, m.status !== 'done'))}
                  >{m.status === 'done' && <Icon name="check" />}</button>
                  <div className="task-body">
                    <div className="task-name">{m.title}</div>
                    {m.status === 'done' && <span className="tag">Completed</span>}
                    {m.status !== 'done' && (
                      <div className="task-meta">
                        {m.due_date && <><i className="dot-amber" /> Due {fmtDate(m.due_date, true)}</>}
                        {!m.due_date && 'Open milestone'}
                      </div>
                    )}
                  </div>
                </div>
              ))}
              <div className="card-note">{milestones.filter((m) => m.status === 'done').length} / {milestones.length} milestones completed</div>
            </div>

            {/* 2. Calendar */}
            <CalendarCard goals={goals} milestones={milestones} />

            {/* 3. Goals 2027 */}
            <div className="dash-card tone-goals">
              <div className="card-head"><Icon name="target" /><h2>Goals 2027</h2></div>
              {goals.length === 0 && <div className="empty" style={{ fontSize: 13 }}>No active goals. Choose the hard goal first.</div>}
              {goals.slice(0, 3).map((g) => (
                <div className="goal-mini" key={g.id}>
                  <div className="goal-mini-title">{g.title}</div>
                  <div className="goal-mini-meta">
                    {g.milestones_done ?? 0}/{g.milestones_total ?? 0} milestones &bull; {g.progress}%
                  </div>
                  <div className="mini-bar"><i style={{ width: `${Math.min(100, Number(g.progress || 0))}%` }} /></div>
                </div>
              ))}
              <button className="clone-link" style={{ alignSelf: 'flex-start', marginTop: 14, fontSize: 12 }} type="button" onClick={() => onNav('goals')}>Open goals</button>
            </div>

            {/* 4. Progress Summary (reference Finance Summary slot, real goal metrics) */}
            <div className="dash-card tone-summary">
              <div className="card-head"><Icon name="chart" /><h2>Progress Summary</h2></div>
              <div className="stat-row"><span className="stat-label">Active goals</span><span className="stat-value">{goals.length}</span></div>
              <div className="stat-row">
                <span className="stat-label">Average progress</span>
                <span className="stat-value">{activeProgress}%</span>
              </div>
              <div className="stat-row">
                <span className="stat-label">Completed</span>
                <span className="stat-value">{done.length}</span>
              </div>
              <div className="stat-row">
                <span className="stat-label">Due in 7 days / overdue</span>
                <span className="stat-value">{dueSoon}</span>
              </div>
              <div className="card-note">{checkins.length} check-ins this period &bull; {(boot.weeklyReview.milestones_done || []).length} milestones done</div>
            </div>

            {/* 5. Check-ins (reference Habit Tracker slot, real 7-day evidence) */}
            <div className="dash-card tone-habits">
              <div className="card-head"><Icon name="habit" /><h2>Check-ins</h2></div>
              <div className="habit-row">
                <div className="habit-name">Daily check-in</div>
                <div className="dots">
                  {last7.map((d) => <i className={checkinDates.has(d) ? 'on' : ''} key={d} />)}
                  <span>{last7Checkins}/7 days</span>
                </div>
              </div>
              <div className="habit-row">
                <div className="habit-name">Protected focus</div>
                <div className="habit-sub">{focusBlock || 'No focus block set'}</div>
              </div>
              <div className="habit-row">
                <div className="habit-name">Recovery / cutoff</div>
                <div className="dots">
                  {last7.map((d) => <i className={recoveryDates.has(d) ? 'on' : ''} key={d} />)}
                  <span>{last7Recovery}/7 days</span>
                </div>
              </div>
              {checkins.length === 0 && (
                <div className="card-note" style={{ paddingTop: 4 }}>No check-ins in the last 7 days.</div>
              )}
              <button className="clone-link" style={{ alignSelf: 'flex-start', marginTop: 12, fontSize: 12 }} type="button" onClick={() => onNav('today')}>Log check-in</button>
            </div>

            {/* 6. Focus & Notes */}
            <div className="dash-card tone-focus">
              <div className="card-head"><Icon name="sparkle" /><h2>Focus &amp; Notes</h2></div>
              <div className="focus-label">Weekly focus:</div>
              <ul className="focus-list">
                {goals.length === 0 && <li>Add a hard goal to set your weekly focus.</li>}
                {goals.slice(0, 3).map((g) => (
                  <li key={g.id}>{g.next_step || g.first_step || g.title}</li>
                ))}
              </ul>
              {plan.goal && (
                <div className="focus-block">
                  <span className="tag ink">Priority: {plan.goal.title}</span>
                  <div style={{ marginTop: 10 }}>Reminder: Check in after your second focus block.</div>
                </div>
              )}
              <div className="card-note">Protocol 8: every difficult choice is a vote for who you are becoming.</div>
            </div>
          </div>

          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginTop: 20, fontSize: 12, color: 'var(--text-muted)' }}>
            <span>{boot.storage === 'sheets' ? 'Connected to HHD 2027 Goals' : boot.storage === 'preview' ? 'Sample preview - not saved' : 'Local JSON storage'}</span>
            <a href={SHEET_URL} target="_blank" rel="noreferrer" style={{ textDecoration: 'underline' }}>Open Google Sheet</a>
          </div>
        </section>
      </div>
    </>
  )
}
