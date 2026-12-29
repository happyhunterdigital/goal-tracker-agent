import React, { useEffect, useState } from 'react'
import { api } from './api.js'
import Dashboard from './Dashboard.jsx'

const TODAY = new Date().toLocaleDateString('sv-SE')
const SHEET_URL = 'https://docs.google.com/spreadsheets/d/1UfgOmsfCLyeJc6TL1vlCsdK0erNCU3t-VrsXJIQRzKE/edit'

const NAV = [
  { id: 'today', label: 'Today', hint: 'Protocol 10' },
  { id: 'goals', label: 'Goals', hint: 'Hard goals' },
  { id: 'review', label: 'Weekly review', hint: 'Evidence' },
  { id: 'protocols', label: 'Protocols & rules', hint: 'Field guide + business rules' },
]

const GOAL_FIELDS = [
  ['title', 'Goal title', 'text', true],
  ['outcome', 'Hard outcome (protocol 1)', 'text', true],
  ['why', 'Why it matters (protocol 3)', 'text', false],
  ['identity', 'Identity statement (protocol 8)', 'text', false],
  ['stretch_note', 'Why it is in the stretch zone (protocol 4)', 'text', false],
  ['first_step', 'Smallest useful step (protocol 5)', 'text', false],
  ['next_step', 'Next clear action (protocol 6)', 'text', false],
  ['focus_block', 'Protected focus block (protocol 7)', 'text', false],
  ['due_date', 'Due date', 'date', false],
  ['priority', 'Priority', 'select', false],
]

function Pill({ children, tone = '' }) {
  return <span className={`pill ${tone}`}>{children}</span>
}

function Bar({ value }) {
  const n = Number(value || 0)
  return (
    <div className={`bar ${n >= 100 ? 'success' : ''}`}>
      <i style={{ width: `${Math.max(0, Math.min(100, n))}%` }} />
    </div>
  )
}

function Progress({ value }) {
  const n = Number(value || 0)
  return (
    <div>
      <div className="bar-label"><span>Progress</span><span>{n}%</span></div>
      <Bar value={n} />
    </div>
  )
}

function Tile({ k, v, sub = '', accent = false }) {
  return (
    <div className="tile">
      <div className="k">{k}</div>
      <div className={`v ${accent ? 'accent' : ''}`}>{v}</div>
      {sub && <div className="sub">{sub}</div>}
    </div>
  )
}

function CheckinForm({ goals, onSave, busy }) {
  const [form, setForm] = useState({
    goal_id: '', did_today: '', blockers: '', next_step: '',
    progress_after: '', identity_evidence: '', recovery: '', energy: '',
  })
  const set = (k) => (e) => setForm((f) => ({ ...f, [k]: e.target.value }))
  const submit = async (e) => {
    e.preventDefault()
    const payload = { ...form }
    for (const key of ['progress_after', 'energy']) {
      payload[key] = payload[key] === '' ? null : Number(payload[key])
    }
    await onSave(payload)
    setForm({
      goal_id: form.goal_id, did_today: '', blockers: '', next_step: '',
      progress_after: '', identity_evidence: '', recovery: '', energy: '',
    })
  }
  return (
    <form className="card" onSubmit={submit}>
      <div className="section-head">
        <h2>Log a check-in</h2>
        <span className="meta">Protocol 6 and 8</span>
      </div>
      <div className="form-grid">
        <div className="field">
          <label htmlFor="ci-goal">Goal</label>
          <select id="ci-goal" value={form.goal_id} onChange={set('goal_id')}>
            <option value="">General check-in</option>
            {goals.filter((g) => g.status === 'active').map((g) => (
              <option key={g.id} value={g.id}>{g.id} - {g.title}</option>
            ))}
          </select>
        </div>
        <div className="field">
          <label htmlFor="ci-progress">Progress after (%)</label>
          <input id="ci-progress" type="number" min="0" max="100" placeholder="Leave blank to keep" value={form.progress_after} onChange={set('progress_after')} />
        </div>
        <div className="field full">
          <label htmlFor="ci-did">What actually moved today</label>
          <textarea id="ci-did" required placeholder="One concrete thing you did, not what you planned" value={form.did_today} onChange={set('did_today')} />
        </div>
        <div className="field">
          <label htmlFor="ci-next">Next step</label>
          <input id="ci-next" placeholder="Single clear action" value={form.next_step} onChange={set('next_step')} />
        </div>
        <div className="field">
          <label htmlFor="ci-blockers">Blockers / early wall</label>
          <input id="ci-blockers" placeholder="Where resistance showed up" value={form.blockers} onChange={set('blockers')} />
        </div>
        <div className="field">
          <label htmlFor="ci-identity">Identity evidence</label>
          <input id="ci-identity" placeholder="Proof you are who you are becoming" value={form.identity_evidence} onChange={set('identity_evidence')} />
        </div>
        <div className="field">
          <label htmlFor="ci-recovery">Recovery / cutoff</label>
          <input id="ci-recovery" placeholder="Daily cutoff or rest protected" value={form.recovery} onChange={set('recovery')} />
        </div>
      </div>
      <div className="form-actions">
        <button className="btn primary" type="submit" disabled={busy}>Save check-in</button>
      </div>
    </form>
  )
}

function GoalModal({ goal, onClose, onSave, busy }) {
  const isEdit = Boolean(goal)
  const [form, setForm] = useState(() => {
    const base = {
      title: '', outcome: '', why: '', identity: '', stretch_note: '',
      first_step: '', next_step: '', focus_block: '', due_date: '', priority: 'P1', notes: '',
    }
    if (goal) Object.assign(base, {
      title: goal.title || '', outcome: goal.outcome || '', why: goal.why || '',
      identity: goal.identity || '', stretch_note: goal.stretch_note || '',
      first_step: goal.first_step || '', next_step: goal.next_step || '',
      focus_block: goal.focus_block || '', due_date: goal.due_date || '',
      priority: goal.priority || 'P2', status: goal.status || 'active',
      progress: goal.progress ?? 0, notes: goal.notes || '',
    })
    return base
  })
  const set = (k) => (e) => setForm((f) => ({ ...f, [k]: e.target.value }))
  const submit = async (e) => {
    e.preventDefault()
    const payload = { ...form }
    if (isEdit) payload.progress = Number(form.progress)
    else delete payload.notes
    await onSave(payload)
  }
  return (
    <div className="overlay" onMouseDown={(e) => e.target === e.currentTarget && onClose()}>
      <div className="modal" role="dialog" aria-modal="true">
        <div className="modal-head">
          <div>
            <div className="eyebrow">{isEdit ? `Protocol 6 - Edit ${goal.id}` : 'Protocol 1 - Choose the hard goal'}</div>
            <h2>{isEdit ? 'Edit goal' : 'Add a hard goal'}</h2>
          </div>
          <button className="btn ghost sm" onClick={onClose} type="button">Close</button>
        </div>
        <form onSubmit={submit}>
          <div className="form-grid">
            {GOAL_FIELDS.map(([key, label, type, required]) => (
              <div className={`field ${key === 'outcome' || key === 'title' ? 'full' : ''}`} key={key}>
                <label htmlFor={`g-${key}`}>{label}</label>
                {type === 'select' ? (
                  <select id={`g-${key}`} value={form[key]} onChange={set(key)}>
                    <option value="P1">P1 - highest</option>
                    <option value="P2">P2</option>
                    <option value="P3">P3</option>
                  </select>
                ) : (
                  <input id={`g-${key}`} type={type} required={required} value={form[key]} onChange={set(key)} />
                )}
              </div>
            ))}
            {isEdit && (
              <>
                <div className="field">
                  <label htmlFor="g-status">Status</label>
                  <select id="g-status" value={form.status} onChange={set('status')}>
                    {['active', 'paused', 'blocked', 'done', 'archived'].map((s) => (
                      <option key={s} value={s}>{s}</option>
                    ))}
                  </select>
                </div>
                <div className="field">
                  <label htmlFor="g-progress">Progress (%)</label>
                  <input id="g-progress" type="number" min="0" max="100" value={form.progress} onChange={set('progress')} />
                </div>
                <div className="field full">
                  <label htmlFor="g-notes">Plan notes</label>
                  <textarea id="g-notes" rows="8" value={form.notes} onChange={set('notes')} />
                </div>
              </>
            )}
          </div>
          <div className="form-actions">
            <button className="btn ghost" type="button" onClick={onClose}>Cancel</button>
            <button className="btn primary" type="submit" disabled={busy}>{isEdit ? 'Save changes' : 'Add goal'}</button>
          </div>
        </form>
      </div>
    </div>
  )
}

function GoalDetail({ detail, onRefresh, onEdit, onAction, busy }) {
  const [milestoneTitle, setMilestoneTitle] = useState('')
  const [milestoneDue, setMilestoneDue] = useState('')
  if (!detail) return null
  const { goal, milestones, checkins } = detail
  const add = async (e) => {
    e.preventDefault()
    if (!milestoneTitle.trim()) return
    await onAction(() => api.addMilestone(goal.id, { title: milestoneTitle, due_date: milestoneDue }))
    setMilestoneTitle('')
    setMilestoneDue('')
  }
  return (
    <div className="card detail">
      <div className="detail-head">
        <div>
          <div className="eyebrow">{goal.id} / {goal.priority} / {goal.status}</div>
          <h2 style={{ marginTop: 8 }}>{goal.title}</h2>
          <p className="lede" style={{ marginTop: 8 }}>{goal.outcome}</p>
        </div>
        <div className="row">
          <button className="btn sm" onClick={() => onEdit(goal)} type="button">Edit</button>
          {goal.status !== 'done' && (
            <button className="btn primary sm" disabled={busy} onClick={() => onAction(() => api.completeGoal(goal.id))} type="button">Complete</button>
          )}
          {goal.status !== 'archived' && (
            <button className="btn ghost sm" disabled={busy} onClick={() => {
              if (window.confirm(`Archive ${goal.id}? History is kept.`)) onAction(() => api.archiveGoal(goal.id))
            }} type="button">Archive</button>
          )}
        </div>
      </div>
      <Progress value={goal.progress} />
      <div className="detail-meta">
        <div><div className="k">Why</div><div className="v">{goal.why || 'Not set'}</div></div>
        <div><div className="k">Identity</div><div className="v">{goal.identity || 'Not set'}</div></div>
        <div><div className="k">Stretch note</div><div className="v">{goal.stretch_note || 'Not set'}</div></div>
        <div><div className="k">First step</div><div className="v">{goal.first_step || 'Not set'}</div></div>
        <div><div className="k">Next step</div><div className="v">{goal.next_step || 'Not set'}</div></div>
        <div><div className="k">Protected focus</div><div className="v">{goal.focus_block || 'Not set'}</div></div>
      </div>
      {goal.notes && (
        <div className="detail-notes">
          <div className="k">Plan notes</div>
          <div className="v">{goal.notes}</div>
        </div>
      )}
      <div className="grid-2">
        <div>
          <div className="section-head"><h3>Milestones</h3><span className="meta">{milestones.filter((m) => m.status === 'done').length} / {milestones.length} done</span></div>
          <div className="milestones">
            {milestones.length === 0 && <div className="empty">No milestones yet. Break the goal into stages (protocol 6).</div>}
            {milestones.map((m) => (
              <div className={`milestone ${m.status === 'done' ? 'done' : ''}`} key={m.id}>
                <div className="row">
                  <button
                    className={`checkbox ${m.status === 'done' ? 'on' : ''}`}
                    onClick={() => onAction(() => api.completeMilestone(m.id, m.status !== 'done'))}
                    type="button"
                    aria-label="Toggle milestone"
                  >{m.status === 'done' ? 'x' : ''}</button>
                  <span className="m-title">{m.title}</span>
                  {m.due_date && <span className="meta">{m.due_date}</span>}
                </div>
                <button className="btn ghost sm" type="button" onClick={() => {
                  if (window.confirm(`Delete milestone "${m.title}"?`)) onAction(() => api.deleteMilestone(m.id))
                }}>Remove</button>
              </div>
            ))}
          </div>
          <form className="inline-add" onSubmit={add}>
            <input placeholder="New milestone" value={milestoneTitle} onChange={(e) => setMilestoneTitle(e.target.value)} />
            <input type="date" style={{ maxWidth: 148 }} value={milestoneDue} onChange={(e) => setMilestoneDue(e.target.value)} />
            <button className="btn sm" type="submit">Add</button>
          </form>
        </div>
        <div>
          <div className="section-head"><h3>Check-ins</h3><span className="meta">{checkins.length} logged</span></div>
          {checkins.length === 0 && <div className="empty">No check-ins for this goal yet.</div>}
          <div className="timeline">
            {checkins.slice(-8).reverse().map((c) => (
              <div className="timeline-item" key={c.id}>
                <div className="timeline-date">{c.date}</div>
                <div className="timeline-body">
                  <strong>{c.did_today}</strong>
                  {c.progress_after !== '' && <div className="meta">Progress {c.progress_after}%</div>}
                  {c.next_step && <div>Next: {c.next_step}</div>}
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  )
}

function TodayView({ boot, onCheckin, busy }) {
  const plan = boot.dailyPlan
  const review = boot.weeklyReview
  const overdue = review.overdue || []
  const stalled = review.stalled_goals || []
  const recent = (review.checkins || []).slice(-6).reverse()
  return (
    <>
      <div className="page-head">
        <div>
          <div className="eyebrow">2027 Goal Strategy / The daily protocol</div>
          <h1>The difficult goal wins</h1>
          <p className="lede">Two focused blocks. Hardest task first. Protected attention. Real recovery.</p>
        </div>
        <span className="meta">{plan.date}</span>
      </div>

      {plan.goal ? (
        <div className="protocol-hero section">
          <div className="hero-kicker">
            <div>
              <div className="eyebrow">Today's primary goal / {plan.goal.id} / {plan.goal.priority}</div>
              <h2 className="hero-title" style={{ marginTop: 8 }}>{plan.goal.title}</h2>
              <p className="hero-outcome">{plan.goal.outcome}</p>
            </div>
            <Pill tone="p1">{plan.goal.progress}% complete</Pill>
          </div>
          <div className="block-list">
            <div className="block first">
              <div className="block-num">01</div>
              <div className="block-label">Deep block 1 - hardest task</div>
              <div className="block-task">{plan.focus_block_1.replace(/^Deep block 1 \(hardest task first\): /, '')}</div>
            </div>
            <div className="block">
              <div className="block-num">02</div>
              <div className="block-label">Deep block 2 - next milestone</div>
              <div className="block-task">{plan.focus_block_2.replace(/^Deep block 2 \(next milestone\): /, '')}</div>
            </div>
          </div>
          <div className="protocol-meta">
            <div><div className="k">Protected focus</div><div className="v">{plan.protected_focus}</div></div>
            <div><div className="k">Recovery</div><div className="v">{plan.recovery}</div></div>
          </div>
        </div>
      ) : (
        <div className="callout section">
          <strong>No active goal.</strong> Add one under Goals before building a daily protocol.
        </div>
      )}

      <div className="grid-2 section">
        <CheckinForm goals={boot.goals} onSave={onCheckin} busy={busy} />
        <div className="stack">
          <div className="card">
            <div className="section-head"><h2>At risk</h2><span className="meta">{overdue.length + stalled.length} {overdue.length + stalled.length === 1 ? 'signal' : 'signals'}</span></div>
            {overdue.length === 0 && stalled.length === 0 && <div className="empty">Nothing overdue or stalled in the last 7 days.</div>}
            {overdue.map((o) => (
              <div className="risk-row" key={`${o.type}-${o.id}`}>
                <span className="name">{o.title}</span>
                <Pill tone="danger">{o.type} / {o.due_date}</Pill>
              </div>
            ))}
            {stalled.map((s) => (
              <div className="risk-row" key={`stalled-${s.id}`}>
                <span className="name">{s.title}</span>
                <Pill tone="warn">No check-in</Pill>
              </div>
            ))}
          </div>
          <div className="card">
            <div className="section-head"><h2>Recent check-ins</h2><span className="meta">Evidence log</span></div>
            {recent.length === 0 && <div className="empty">Log your first check-in to build an evidence trail.</div>}
            <div className="timeline">
              {recent.map((c) => (
                <div className="timeline-item" key={c.id}>
                  <div className="timeline-date">{c.date}</div>
                  <div className="timeline-body"><strong>{c.did_today}</strong>{c.identity_evidence && <div className="meta">Evidence: {c.identity_evidence}</div>}</div>
                </div>
              ))}
            </div>
          </div>
          <div className="callout">
            <strong>Protocol 8 - Identity shift.</strong> Every difficult choice is a vote for who you are becoming. Record the evidence.
          </div>
        </div>
      </div>
    </>
  )
}

function GoalsView({ boot, onRefresh, onEdit, onAction, onAdd, busy }) {
  const [selected, setSelected] = useState('')
  const [detail, setDetail] = useState(null)
  const goals = boot.goals || []
  const active = goals.filter((g) => g.status === 'active')
  const done = goals.filter((g) => g.status === 'done')
  const overdue = (boot.weeklyReview.overdue || []).filter((o) => o.type === 'goal').length
  const avg = active.length ? Math.round(active.reduce((s, g) => s + Number(g.progress || 0), 0) / active.length) : 0

  useEffect(() => {
    if (!selected) { setDetail(null); return }
    let live = true
    api.getGoal(selected).then((d) => { if (live) setDetail(d) }).catch(() => {})
    return () => { live = false }
  }, [selected, boot])

  const act = async (fn) => {
    await onAction(fn)
    if (detail) setDetail(await api.getGoal(detail.goal.id))
  }

  return (
    <>
      <div className="page-head">
        <div>
          <div className="eyebrow">Protocol 1 and 6 / Hard goals and clear next steps</div>
          <h1>Choose the hard goal</h1>
          <p className="lede">Name the real outcome, drop the easy substitute, break it into visible milestones.</p>
        </div>
        <button className="btn primary" onClick={onAdd} type="button">Add hard goal</button>
      </div>

      <div className="tiles section">
        <Tile k="Active goals" v={active.length} accent />
        <Tile k="Completed" v={done.length} />
        <Tile k="Average progress" v={`${avg}%`} />
        <Tile k="Overdue" v={overdue} sub="Goals past due date" />
      </div>

      <div className="section">
        <div className="section-head"><span className="eyebrow">All goals</span><span className="meta">Sorted by priority, then due date</span></div>
        <div className="goal-list">
          {goals.length === 0 && <div className="card empty">No goals yet. Use "Add hard goal" to start with an outcome worth the climb.</div>}
          {goals.map((g) => (
            <button
              key={g.id}
              type="button"
              className={`goal-row ${selected === g.id ? 'selected' : ''}`}
              onClick={() => setSelected(selected === g.id ? '' : g.id)}
              style={{ textAlign: 'left', width: '100%' }}
            >
              <span className="goal-id">{g.id}</span>
              <span>
                <span className="goal-title">{g.title}</span>
                <span className="goal-outcome" style={{ display: 'block' }}>{g.outcome}</span>
              </span>
              <span className="hide-sm"><Pill tone={g.priority === 'P1' ? 'p1' : ''}>{g.priority} / {g.status}</Pill></span>
              <span className={`goal-date hide-sm ${g.due_date && g.due_date < TODAY && g.status === 'active' ? 'late' : ''}`}>{g.due_date || 'No date'}</span>
              <span className="goal-progress">{g.progress}%</span>
            </button>
          ))}
        </div>
      </div>

      {detail && (
        <div className="section">
          <GoalDetail
            detail={detail}
            onRefresh={onRefresh}
            onEdit={(g) => onEdit(g)}
            onAction={act}
            busy={busy}
          />
        </div>
      )}
    </>
  )
}

function ReviewView({ boot }) {
  const r = boot.weeklyReview
  const active = r.goals || []
  const checkins = r.checkins || []
  return (
    <>
      <div className="page-head">
        <div>
          <div className="eyebrow">Protocol 6 / Weekly review</div>
          <h1>State the signal</h1>
          <p className="lede">What moved, what stalled, what is overdue, and the one next step for each goal.</p>
        </div>
        <span className="meta">{r.period.start} to {r.period.end}</span>
      </div>

      <div className="tiles section">
        <Tile k="Active goals" v={active.length} accent />
        <Tile k="Check-ins" v={checkins.length} sub="This period" />
        <Tile k="Milestones done" v={(r.milestones_done || []).length} />
        <Tile k="Overdue items" v={(r.overdue || []).length} />
      </div>

      <div className="grid-2 section">
        <div className="card">
          <div className="section-head"><h2>Goal progress</h2><span className="meta">{active.length} active</span></div>
          {active.length === 0 && <div className="empty">No active goals.</div>}
          {active.map((g) => (
            <div key={g.id} style={{ marginBottom: 20 }}>
              <div className="row" style={{ justifyContent: 'space-between', marginBottom: 8 }}>
                <span style={{ color: 'var(--text-primary)', fontWeight: 600, fontSize: 14 }}>
                  <span className="meta" style={{ marginRight: 8 }}>{g.id}</span>{g.title}
                </span>
                <Pill tone={g.priority === 'P1' ? 'p1' : ''}>{g.priority}</Pill>
              </div>
              <Bar value={g.progress} />
              <div className="meta" style={{ marginTop: 6 }}>
                {g.progress}% / {g.milestones_done} of {g.milestones_total} milestones / next: {g.next_step || 'not set'}
              </div>
            </div>
          ))}
        </div>
        <div className="stack">
          <div className="card">
            <div className="section-head"><h2>Overdue and due soon</h2></div>
            {(r.overdue || []).concat(r.due_soon || []).length === 0 && <div className="empty">Nothing due this week.</div>}
            {(r.overdue || []).concat(r.due_soon || []).map((o) => (
              <div className="risk-row" key={`${o.type}-${o.id}`}>
                <span className="name">{o.title}</span>
                <Pill tone={r.overdue.includes(o) ? 'danger' : 'warn'}>{o.due_date}</Pill>
              </div>
            ))}
          </div>
          <div className="card">
            <div className="section-head"><h2>Identity evidence</h2><span className="meta">Protocol 8</span></div>
            {(r.identity_evidence || []).length === 0 && <div className="empty">No identity evidence logged this period.</div>}
            {(r.identity_evidence || []).map((e, i) => (
              <div className="risk-row" key={i}><span className="name">{e.identity_evidence}</span><span className="meta">{e.date}</span></div>
            ))}
          </div>
        </div>
      </div>

      <div className="section">
        <div className="section-head"><span className="eyebrow">Protocol prompts</span><span className="meta">Use these in your review</span></div>
        <div className="grid-3">
          {(r.protocol_prompts || []).map((prompt) => (
            <div className="card flat" key={prompt} style={{ fontSize: 14, lineHeight: 22, color: 'var(--text-secondary)' }}>{prompt}</div>
          ))}
        </div>
      </div>
    </>
  )
}

function ProtocolsView({ boot }) {
  const rules = boot.rules || []
  const source = boot.rulesSource || 'Hormozi, 10 Rules to Win in Business'
  return (
    <>
      <div className="page-head">
        <div>
          <div className="eyebrow">Goal Strategy / Field Guide for Builders 2027</div>
          <h1>The 10 protocols</h1>
          <p className="lede">The rules this tracker is built around. Transcribed from your field guide cards, plus the 10 business rules you supplied.</p>
        </div>
        <span className="meta">10 protocols / 10 business rules</span>
      </div>
      <div className="protocol-grid">
        {(boot.protocols || []).map((p) => (
          <div className="protocol-card" key={p.number}>
            <div className="num">{String(p.number).padStart(2, '0')}</div>
            <h3>{p.name}</h3>
            <div className="principle">{p.principle}</div>
            <div className="why">{p.why}</div>
            <ol>{p.steps.map((s) => <li key={s}>{s}</li>)}</ol>
          </div>
        ))}
      </div>

      <div className="page-head" style={{ marginTop: 56 }}>
        <div>
          <div className="eyebrow">Business operating rules</div>
          <h1>The 10 business rules</h1>
          <p className="lede">Operating rules for offers, pricing, outreach and delivery. Source: {source}.</p>
        </div>
        <span className="meta">10 rules</span>
      </div>
      <div className="protocol-grid">
        {rules.map((r) => (
          <div className="protocol-card rule" key={r.number}>
            <div className="num">{String(r.number).padStart(2, '0')}</div>
            <h3>{r.name}</h3>
            <div className="principle">{r.principle}</div>
          </div>
        ))}
      </div>
    </>
  )
}

function Coach({ onClose }) {
  const [log, setLog] = useState([{ role: 'agent', text: 'Goal Tracker ready. Ask about your goals, a daily plan, or your weekly review.' }])
  const [text, setText] = useState('')
  const [busy, setBusy] = useState(false)
  const send = async (e) => {
    e.preventDefault()
    const msg = text.trim()
    if (!msg || busy) return
    setLog((l) => [...l, { role: 'user', text: msg }])
    setText('')
    setBusy(true)
    try {
      const res = await api.chat(msg)
      setLog((l) => [...l, { role: 'agent', text: res.reply || 'No reply.' }])
    } catch (err) {
      setLog((l) => [...l, { role: 'agent', text: `Model unavailable: ${err.message}` }])
    } finally {
      setBusy(false)
    }
  }
  return (
    <aside className="coach">
      <div className="coach-head">
        <div><div className="eyebrow">ADK Agent</div><h3>Coach</h3></div>
        <button className="btn ghost sm" onClick={onClose} type="button">Close</button>
      </div>
      <div className="coach-log">
        {log.map((m, i) => <div className={`msg ${m.role}`} key={i}>{m.text}</div>)}
      </div>
      <form className="coach-form" onSubmit={send}>
        <input placeholder="Ask the agent..." value={text} onChange={(e) => setText(e.target.value)} />
        <button className="btn primary sm" disabled={busy} type="submit">Send</button>
      </form>
    </aside>
  )
}

export default function App() {
  const [preview, setPreview] = useState(() => new URLSearchParams(window.location.search).get('preview') === '1')
  const [boot, setBoot] = useState(null)
  const [tab, setTab] = useState('dashboard')
  const [error, setError] = useState('')
  const [toast, setToast] = useState('')
  const [busy, setBusy] = useState(false)
  const [modal, setModal] = useState(null)
  const [coachOpen, setCoachOpen] = useState(false)

  const load = async (isPreview = preview) => {
    try {
      setBoot(await api.bootstrap(isPreview))
      setError('')
    } catch (err) {
      setError(err.message)
    }
  }
  useEffect(() => { load(preview) }, [])

  const exitPreview = () => {
    setPreview(false)
    window.history.replaceState({}, '', window.location.pathname)
    load(false)
  }

  const flash = (msg) => { setToast(msg); window.setTimeout(() => setToast(''), 2800) }
  const act = async (fn, success = 'Saved') => {
    if (preview) { flash('Exit preview to save changes'); return false }
    setBusy(true)
    try {
      await fn()
      await load(preview)
      flash(success)
      return true
    } catch (err) {
      setError(err.message)
      return false
    } finally {
      setBusy(false)
    }
  }
  const go = (target) => {
    if (target === 'exit-preview') { exitPreview(); return }
    setTab(target)
    window.scrollTo({ top: 0, behavior: 'smooth' })
  }

  if (!boot) {
    return (
      <div style={{ padding: 64, display: 'grid', placeContent: 'center', gap: 16 }}>
        <div className="eyebrow">happyhunterdigital / 2027 Goal Strategy</div>
        {error ? <div className="error">{error}</div> : <h1>Loading your goals...</h1>}
      </div>
    )
  }

  const activeCount = (boot.goals || []).filter((g) => g.status === 'active').length
  const doneCount = (boot.goals || []).filter((g) => g.status === 'done').length

  if (tab === 'dashboard') {
    return (
      <>
        {error && <div className="error" style={{ margin: 20, maxWidth: 1100, marginInline: 'auto' }}>{error}</div>}
        <Dashboard
          boot={boot}
          preview={preview}
          onRefresh={() => load(preview)}
          onAction={(fn) => act(fn, 'Saved')}
          onNav={go}
          onAddGoal={() => preview ? flash('Exit preview to add a goal') : setModal({ mode: 'add' })}
          onCoach={() => setCoachOpen(true)}
        />
        {modal && (
          <GoalModal
            goal={modal.goal}
            busy={busy}
            onClose={() => setModal(null)}
            onSave={async (payload) => {
              const ok = await act(() => api.addGoal(payload), 'Goal added')
              if (ok) setModal(null)
            }}
          />
        )}
        {coachOpen && <Coach onClose={() => setCoachOpen(false)} />}
        {toast && <div className="toast">{toast}</div>}
      </>
    )
  }

  return (
    <div className="app">
      <header className="topbar">
        <div className="brand">
          <img src="/assets/happyhunterdigital_logo.jpg" alt="happyhunterdigital" />
          <span className="brand-name">happyhunter<span>digital</span></span>
          <span className="brand-divider" />
          <span className="brand-context">2027 Goal Strategy</span>
        </div>
        <div className="topbar-right">
          <button className="btn sm ghost" onClick={() => go('dashboard')} type="button">Dashboard</button>
          <span className="sync"><i className={`dot ${boot.storage === 'sheets' ? '' : 'off'}`} />{boot.sheetTitle}</span>
          <a className="external" href={SHEET_URL} target="_blank" rel="noreferrer">Open Sheet</a>
          <button className={`btn sm ${coachOpen ? 'primary' : 'ghost'}`} onClick={() => setCoachOpen((v) => !v)} type="button">Coach</button>
        </div>
      </header>

      <nav className="rail" aria-label="Main navigation">
        <div>
          <div className="rail-label">Workspace</div>
          <div className="nav">
            <button className="nav-item" onClick={() => go('dashboard')} type="button"><span>Home Dashboard</span></button>
            {NAV.map((n) => (
              <button key={n.id} className={`nav-item ${tab === n.id ? 'active' : ''}`} onClick={() => go(n.id)} type="button">
                <span>{n.label}</span>
                {n.id === 'goals' && <span className="count">{activeCount}</span>}
                {n.id === 'review' && <span className="count">{(boot.weeklyReview.checkins || []).length}</span>}
              </button>
            ))}
          </div>
        </div>
        <div className="rail-foot">
          <div className="rail-note">
            <strong>{boot.storage === 'sheets' ? 'Sheets connected.' : 'Local JSON storage.'}</strong> {doneCount} completed of {(boot.goals || []).length} goals. Every write is saved.
          </div>
          <div className="protocol-strip" aria-hidden="true">
            {Array.from({ length: 10 }, (_, i) => <i className={i < Math.min(10, activeCount + doneCount) ? 'on' : ''} key={i} />)}
          </div>
        </div>
      </nav>

      <main className="main">
        {preview && (
          <div className="preview-banner" style={{ maxWidth: 900 }}>
            <span>Sample preview. These goals are not saved to your Google Sheet.</span>
            <button className="clone-link" type="button" onClick={exitPreview}>Use my real Sheet</button>
          </div>
        )}
        {error && <div className="error section" style={{ marginBottom: 24 }}>{error}</div>}
        {tab === 'today' && (
          <TodayView
            boot={boot}
            busy={busy}
            onCheckin={(body) => act(() => api.logCheckin(body), 'Check-in saved')}
          />
        )}
        {tab === 'goals' && (
          <GoalsView
            boot={boot}
            busy={busy}
            onRefresh={() => load(preview)}
            onAdd={() => setModal({ mode: 'add' })}
            onEdit={(goal) => setModal({ mode: 'edit', goal })}
            onAction={(fn) => act(fn, 'Goal updated')}
          />
        )}
        {tab === 'review' && <ReviewView boot={boot} />}
        {tab === 'protocols' && <ProtocolsView boot={boot} />}
      </main>

      {modal && (
        <GoalModal
          goal={modal.goal}
          busy={busy}
          onClose={() => setModal(null)}
          onSave={async (payload) => {
            const ok = await act(
              () => modal.mode === 'add' ? api.addGoal(payload) : api.updateGoal(modal.goal.id, payload),
              modal.mode === 'add' ? 'Goal added' : 'Goal updated',
            )
            if (ok) setModal(null)
          }}
        />
      )}
      {coachOpen && <Coach onClose={() => setCoachOpen(false)} />}
      {toast && <div className="toast">{toast}</div>}
    </div>
  )
}
