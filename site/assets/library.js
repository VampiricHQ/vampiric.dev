const library = document.querySelector('#icons')
const query = library.querySelector('input')
const family = library.querySelector('select')
const results = library.querySelector('output')
const tiles = library.querySelector('.tiles')
const more = library.querySelector('.more')
const preview = library.querySelector('dialog')
let matches = []

function showIcon(name, group) {
  const [still, motion] = preview.querySelectorAll('a')
  still.href = '/assets/still/' + name + '.svg'
  motion.href = '/assets/motion/' + name + '.svg'
  preview.querySelector('img').src = motion.href
  preview.querySelector('h3').textContent = name
  preview.querySelector('p').textContent = group + ' · 24 × 24'
  preview.showModal()
}

function appendBatch() {
  const start = tiles.childElementCount
  for (const [name, group] of matches.slice(start, start + 64)) {
    const button = document.createElement('button')
    const icon = new Image(42, 42)
    icon.alt = ''
    icon.loading = 'lazy'
    icon.src = '/assets/still/' + name + '.svg'
    button.append(icon, name)
    button.onclick = () => showIcon(name, group)
    tiles.append(button)
  }
  more.hidden = tiles.childElementCount >= matches.length
}

fetch('/assets/catalog.json').then(response => response.json()).then(icons => {
  function filter() {
    const words = query.value.toLowerCase().trim().split(/\s+/)
    matches = icons.filter(([name, group, tags]) =>
      (!family.value || group === family.value) &&
      words.every(word => (name + ' ' + tags).toLowerCase().includes(word)))
    results.textContent = matches.length ? matches.length.toLocaleString() + ' found' : 'No matches. Try another name or family.'
    tiles.replaceChildren()
    appendBatch()
  }
  query.oninput = family.onchange = filter
  more.onclick = appendBatch
  filter()
}).catch(() => { results.textContent = 'Couldn’t load icons. Download the ZIP above.' })
