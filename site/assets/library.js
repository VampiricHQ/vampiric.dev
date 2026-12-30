;(() => {
  const library = document.querySelector('#icons')
  const find = selector => library.querySelector(selector)
  const query = find('input[type=search]')
  const [family, sort] = library.querySelectorAll('select')
  const tiles = find('.tiles')
  const preview = find('dialog')
  const pager = find('.pager')
  const page = find('.pager input')
  const moving = find('.moving input')
  const offline = document.querySelector('#offline-data')
  const prefix = offline ? '' : '/assets/'
  const pageSize = 72
  const start = new URLSearchParams(location.search)
  let matches = []
  let current
  let motionURL
  let svg

  function updateURL() {
    if (offline) return
    const params = new URLSearchParams()
    if (query.value) params.set('q', query.value)
    if (family.value) params.set('family', family.value)
    if (sort.value !== 'best') params.set('sort', sort.value)
    if (Number(page.value) > 1) params.set('page', page.value)
    if (preview.open) params.set('icon', current.name)
    const anchor = preview.open ? '' : location.hash
    history.replaceState(null, '', location.pathname + (params.size ? '?' + params : '') + anchor)
  }

  function showVariant() {
    const name = current.name
    const animated = moving.checked
    const snippet = find('.snippet code')
    snippet.textContent = `<span class="vi vi-${name}${animated ? ' vi-motion' : ''}" aria-hidden="true"></span>`
    window.highlightCode(snippet)
    const file = prefix + (animated ? 'motion/' : 'still/') + name + '.svg'
    const url = animated && motionURL ? motionURL : file
    find('.specimen img').src = url
    find('.download').href = url
    if (!offline) find('.download').download = name + (animated ? '-motion' : '') + '.svg'
    find('.notice').textContent = ''
  }

  async function readSVG(path) {
    const response = await fetch(prefix + path)
    if (!response.ok) throw new Error('Missing SVG')
    return response.text()
  }

  async function showIcon(icon) {
    current = icon
    const {name, group} = icon
    find('#icon-name').textContent = name
    find('.details').textContent = group + ' · 24 × 24'
    moving.checked = false
    moving.disabled = !offline
    find('.raw').disabled = true
    showVariant()
    preview.showModal()
    updateURL()
    if (offline) return
    try {
      // Signature includes hand-animated marks. Use the same files as the offline picker.
      const [still, motion] = await Promise.all([
        readSVG('still/' + name + '.svg'),
        group === 'Signature' ? readSVG('motion/' + name + '.svg') : null
      ])
      if (current !== icon || !preview.open) return
      svg = [still, motion ?? still.replace('<g>', library.dataset.pulse)]
      motionURL = URL.createObjectURL(new Blob([svg[1]], {type: 'image/svg+xml'}))
      moving.disabled = find('.raw').disabled = false
    } catch {
      if (current === icon) find('.notice').textContent = 'SVG unavailable. Try again or download the ZIP.'
    }
  }

  function render(number, jump = false) {
    const pages = Math.max(1, Math.ceil(matches.length / pageSize))
    const selected = Math.max(1, Math.min(Math.trunc(number) || 1, pages))
    const offset = (selected - 1) * pageSize
    page.value = selected
    page.max = pages
    find('.pager span').textContent = pages
    pager.hidden = pages === 1
    find('.previous').disabled = selected === 1
    find('.next-page').disabled = selected === pages
    find('output').textContent = matches.length
      ? `${offset + 1}–${Math.min(offset + pageSize, matches.length)} of ${matches.length.toLocaleString('en-US')} icons`
      : 'No matches. Try a different word or clear the filters.'
    find('.reset').hidden = !query.value && !family.value && sort.value === 'best'
    tiles.replaceChildren()
    for (const item of matches.slice(offset, offset + pageSize)) {
      const button = document.createElement('button')
      const image = new Image(38, 38)
      image.loading = 'lazy'
      image.alt = ''
      image.src = prefix + 'still/' + item.name + '.svg'
      button.append(image, item.name)
      button.onclick = () => showIcon(item)
      tiles.append(button)
    }
    updateURL()
    if (jump) {
      tiles.firstElementChild?.focus({preventScroll:true})
      find('.icon-summary').scrollIntoView()
    }
  }

  function init(rows) {
    const icons = rows.map(([name, group, tags]) => ({
      name, group, stem: name.replace(/^(mdi|tabler|lucide)-/, ''),
      terms: [name, group, tags].join(' ').toLowerCase().replaceAll('-', ' ')
    }))
    function filter(number = 1) {
      const term = query.value.trim().toLowerCase().replace(/^vi-/, '')
      const words = term.split(/[-\s]+/).filter(Boolean)
      const slug = words.join('-')
      matches = icons.filter(({group, terms}) => {
        if (family.value === 'Vampiric') {
          if (['Lucide','Tabler','Material'].includes(group)) return false
        } else if (family.value && group !== family.value) return false
        return words.every(word => terms.includes(word))
      })
      if (sort.value !== 'best') {
        const order = sort.value === 'az' ? 1 : -1
        matches.sort((a, b) => order * a.name.localeCompare(b.name, 'en'))
      } else if (slug) {
        const rank = item => item.name === slug ? 0 : item.stem === slug ? 1 :
          item.stem.startsWith(slug) ? 2 : item.stem.includes(slug) ? 3 : 4
        matches.sort((a, b) => rank(a) - rank(b))
      }
      render(number)
    }
    query.value = start.get('q') || ''
    family.value = start.get('family') || ''
    if (family.selectedIndex < 0) family.selectedIndex = 0
    if (['az','za'].includes(start.get('sort'))) sort.value = start.get('sort')
    query.oninput = family.onchange = sort.onchange = () => filter()
    find('.reset').onclick = () => {
      query.value = family.value = ''
      sort.value = 'best'
      filter()
      query.focus()
    }
    for (const topic of library.querySelectorAll('.topics button')) {
      topic.onclick = () => {
        query.value = topic.textContent
        family.value = ''
        filter()
        query.focus()
      }
    }
    filter(start.get('page'))
    const linked = icons.find(icon => icon.name === start.get('icon'))
    if (linked) showIcon(linked)
    // The asynchronous grid pushes the installation section down after first paint.
    else if (location.hash === '#install') document.getElementById('install')?.scrollIntoView()
  }

  async function copy(text) {
    try {
      await navigator.clipboard.writeText(text)
      find('.notice').textContent = 'Copied to clipboard'
    } catch {
      const field = document.createElement('textarea')
      field.readOnly = true
      field.value = text
      find('.notice').replaceChildren('Select and copy manually', field)
      field.select()
    }
  }

  find('.markup').onclick = () => copy(find('.snippet code').textContent)
  find('.raw').onclick = () => copy(svg[Number(moving.checked)])
  find('.share').onclick = () => copy(location.href)
  find('.setup a').onclick = () => preview.close()
  moving.onchange = showVariant
  preview.onclose = () => {
    if (motionURL) URL.revokeObjectURL(motionURL)
    motionURL = current = null
    updateURL()
  }
  find('.previous').onclick = () => render(Number(page.value) - 1, true)
  find('.next-page').onclick = () => render(Number(page.value) + 1, true)
  page.onchange = () => render(Number(page.value), true)
  document.addEventListener('keydown', e => {
    if (e.key === '/' && !preview.open && !e.ctrlKey && !e.metaKey && !e.altKey && e.target !== query) {
      e.preventDefault()
      query.focus()
    }
  })

  if (offline) {
    find('.raw').hidden = find('.share').hidden = find('.setup').hidden = true
    const link = find('.download')
    link.removeAttribute('download')
    link.target = '_blank'
    link.textContent = 'Open SVG'
    init(JSON.parse(offline.textContent))
  } else {
    fetch('/assets/catalog.json').then(response => response.json()).then(init)
      .catch(() => { find('output').textContent = 'Couldn’t load the catalog. Download the ZIP above.' })
  }
})()
