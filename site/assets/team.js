// Keep the offline snapshot intact until both repositories have responded.
async function feed(repo) {
  const url = `https://raw.githubusercontent.com/maplepreneur/${repo}/leaderboard/leaderboard.json`
  const response = await fetch(url, { credentials: 'omit' })
  if (!response.ok) throw new Error(`Missing leaderboard for ${repo}`)
  return response.json()
}

function element(tag, text) {
  const node = document.createElement(tag)
  if (text !== undefined) node.textContent = text
  return node
}

function profile(handle) {
  const link = element('a', '@' + handle)
  link.href = 'https://github.com/' + handle
  return link
}

function ranking(counts, peak) {
  const list = element('ol')
  list.className = 'ranking'
  const sorted = [...counts].sort(([a, x], [b, y]) => y - x || a.localeCompare(b))
  for (const [handle, count] of sorted) {
    const row = element('li')
    const meter = element('meter')
    meter.max = peak
    meter.value = count
    meter.setAttribute('aria-hidden', 'true')
    row.append(profile(handle), meter, element('strong', count.toLocaleString('en-US')))
    list.append(row)
  }
  return list
}

function updateCredits(feeds) {
  const people = new Set()
  const daily = new Map()
  const total = new Map()
  let peak = 0
  for (const { people: handles, daily: days } of feeds) {
    for (const handle of handles) {
      if (!/^[a-z0-9-]+$/.test(handle)) throw new Error('Invalid contributor')
      people.add(handle)
    }
    for (const [day, entries] of Object.entries(days)) {
      if (!/^\d{4}-\d{2}-\d{2}$/.test(day)) throw new Error('Invalid date')
      if (!daily.has(day)) daily.set(day, new Map())
      const counts = daily.get(day)
      for (const [handle, lines] of Object.entries(entries)) {
        if (!people.has(handle) || !Number.isSafeInteger(lines) || lines <= 0) throw new Error('Invalid count')
        counts.set(handle, (counts.get(handle) || 0) + lines)
        total.set(handle, (total.get(handle) || 0) + lines)
        peak = Math.max(peak, counts.get(handle))
      }
    }
  }
  if (!total.size) return
  const saved = document.querySelector('#credits')
  const next = saved.cloneNode(true)
  const contributors = next.querySelector('.contributors')
  contributors.replaceChildren()
  for (const handle of [...people].sort()) {
    const link = profile(handle)
    const avatar = element('img')
    avatar.width = avatar.height = 44
    avatar.alt = ''
    avatar.src = saved.querySelector(`a[href="${link.href}"] img`)?.src || link.href + '.png?size=128'
    link.prepend(avatar)
    contributors.append(link)
  }
  const dates = [...daily.keys()].sort().reverse()
  next.querySelector('p time').textContent = dates[0]
  next.querySelector('.ranking').replaceWith(ranking(total, Math.max(...total.values())))
  const details = next.querySelector('details')
  details.replaceChildren(details.querySelector('summary'))
  for (const day of dates) {
    if (!daily.get(day).size) continue
    const heading = element('h3')
    heading.append(element('time', day))
    details.append(heading, ranking(daily.get(day), peak))
  }
  saved.replaceWith(next)
}

Promise.all(['vampiric.dev', 'vampiric-web'].map(feed))
  .then(updateCredits)
  .catch(error => console.warn('Using saved team credits', error))
