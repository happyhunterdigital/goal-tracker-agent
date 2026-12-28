async function req(path, options = {}) {
  const res = await fetch(`/api${path}`, {
    headers: { 'Content-Type': 'application/json' },
    ...options,
  })
  const data = await res.json().catch(() => ({}))
  if (!res.ok) throw new Error(typeof data.detail === 'string' ? data.detail : 'Request failed')
  return data
}

export const api = {
  bootstrap: (preview = false) => req(preview ? '/bootstrap?preview=1' : '/bootstrap'),
  getGoal: (id) => req(`/goals/${encodeURIComponent(id)}`),
  addGoal: (body) => req('/goals', { method: 'POST', body: JSON.stringify(body) }),
  updateGoal: (id, body) => req(`/goals/${encodeURIComponent(id)}`, { method: 'PATCH', body: JSON.stringify(body) }),
  completeGoal: (id, body = {}) => req(`/goals/${encodeURIComponent(id)}/complete`, { method: 'POST', body: JSON.stringify(body) }),
  archiveGoal: (id) => req(`/goals/${encodeURIComponent(id)}/archive`, { method: 'POST' }),
  addMilestone: (id, body) => req(`/goals/${encodeURIComponent(id)}/milestones`, { method: 'POST', body: JSON.stringify(body) }),
  completeMilestone: (id, done) => req(`/milestones/${encodeURIComponent(id)}`, { method: 'PATCH', body: JSON.stringify({ done }) }),
  deleteMilestone: (id) => req(`/milestones/${encodeURIComponent(id)}`, { method: 'DELETE' }),
  logCheckin: (body) => req('/checkins', { method: 'POST', body: JSON.stringify(body) }),
  chat: (message) => req('/chat', { method: 'POST', body: JSON.stringify({ message }) }),
}
