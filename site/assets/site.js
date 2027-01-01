const menu = document.querySelector('.menu')
function collapse() { menu.setAttribute('aria-expanded','false') }
menu.addEventListener('click', () => menu.setAttribute('aria-expanded', String(menu.getAttribute('aria-expanded') !== 'true')))
document.querySelector('#menu-links').addEventListener('click', collapse)
document.addEventListener('keydown', e => {
  if (e.key === 'Escape' && menu.getAttribute('aria-expanded') === 'true') {
    collapse()
    menu.focus()
  }
})
document.querySelectorAll('[data-state]').forEach(btn => btn.addEventListener('click', () => {
  const published = btn.dataset.state === 'published'
  document.querySelectorAll('[data-state]').forEach(item => item.setAttribute('aria-pressed',String(btn === item)))
  document.getElementById('list').textContent = published ? 'First snow' : 'No published posts'
  const detail = document.getElementById('detail')
  detail.classList.toggle('missing-status',!published)
  detail.textContent = published ? '200 · Post opens' : '404 · Not found'
}))
document.querySelectorAll('.copy').forEach(btn => {
  btn.addEventListener('click', async () => {
    const code = btn.closest('.editor').querySelector('code')
    const hint = btn.querySelector('span')
    try {
      await navigator.clipboard.writeText(code.textContent)
      hint.textContent = 'Copied'
    } catch {
      const range = document.createRange()
      range.selectNodeContents(code)
      const selection = window.getSelection()
      selection.removeAllRanges()
      selection.addRange(range)
      hint.textContent = 'Selected'
    }
    setTimeout(() => { hint.textContent = '' }, 2200)
  })
})
const framework = document.getElementById('framework')
if (framework) {
  const update = () => {
    const option = framework.selectedOptions[0]
    document.getElementById('initials').textContent = option.dataset.mark
    document.getElementById('compare-name').textContent = option.textContent
    document.getElementById('compare-lang').textContent = option.dataset.lang
    if (!matchMedia('(prefers-reduced-motion: reduce)').matches) {
      document.querySelector('.rival').animate([{opacity:.2,transform:'translateY(5px)'},{opacity:1,transform:'none'}],{duration:300})
    }
  }
  framework.addEventListener('change',update)
  if (framework.selectedIndex !== 0) update()
}

const scene = document.querySelector('video[data-scene]')
if (scene) {
  const toggle = document.querySelector('.playback')
  const reduced = matchMedia('(prefers-reduced-motion: reduce)')
  function play() {
    if (!scene.src) scene.src = scene.dataset.scene
    scene.play().catch(() => { toggle.textContent = 'Play animation' })
  }
  scene.onplaying = () => { toggle.textContent = 'Pause animation' }
  scene.onpause = () => { toggle.textContent = 'Play animation' }
  toggle.hidden = false
  toggle.onclick = () => scene.paused ? play() : scene.pause()
  reduced.onchange = () => { if (reduced.matches) scene.pause() }
  if (!reduced.matches && !navigator.connection?.saveData) play()
}

const catalog = document.querySelector('.eco-browse')
if (catalog) {
  const form = document.querySelector('.eco-search')
  const input = form.elements.q
  const results = document.querySelector('.eco-results')
  const list = results.querySelector('.eco-list')
  const status = results.querySelector('[role=status]')
  const normalize = text => text.toLowerCase().replace(/[^a-z0-9]+/g, ' ').trim()
  const entries = Array.from(catalog.querySelectorAll('.eco-list a'), row => {
    const name = normalize(row.querySelector('code').textContent)
    const title = normalize(row.querySelector('h3').textContent)
    const description = normalize(row.querySelector('p').textContent + ' ' + row.dataset.search)
    return { row, name, title, description }
  })

  function search() {
    const query = normalize(input.value).replace(/^vamp (add )?/, '')
    const terms = query.split(' ')
    const matches = []
    if (query) {
      for (const { row, name, title, description } of entries) {
        let score = name === 'vamp ' + query || title === query ? 100 : 0
        for (const term of terms) {
          if (name.slice(5).includes(term) || title.includes(term)) score += 3
          else if (description.includes(term)) score++
          else { score = 0; break }
        }
        if (score) matches.push({ row, score })
      }
    }
    matches.sort((a, b) => b.score - a.score)
    list.replaceChildren(...matches.map(match => match.row.cloneNode(true)))
    catalog.hidden = !!query
    results.hidden = !query
    status.textContent = matches.length === 1 ? '1 extension' : matches.length + ' extensions'
    results.querySelector('p').hidden = matches.length > 0
  }

  function updateSearch() {
    search()
    const url = new URL(location.href)
    url.hash = ''
    if (input.value.trim()) url.searchParams.set('q', input.value.trim())
    else url.searchParams.delete('q')
    history.replaceState(null, '', url)
  }

  form.addEventListener('submit', event => {
    event.preventDefault()
    updateSearch()
    list.querySelector('a')?.focus()
  })
  input.addEventListener('input', updateSearch)
  results.querySelector('button').onclick = () => {
    input.value = ''
    updateSearch()
    input.focus()
  }
  function restoreSearch() {
    input.value = new URLSearchParams(location.search).get('q') || ''
    search()
  }
  window.addEventListener('popstate', restoreSearch)
  restoreSearch()
}
