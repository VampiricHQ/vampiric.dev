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
  document.getElementById('list').textContent = published ? '200 · First snow' : '200 · Empty list'
  const detail = document.getElementById('detail')
  detail.classList.toggle('missing-status',!published)
  detail.textContent = published ? '200 · Post body' : '404 · Not found'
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
