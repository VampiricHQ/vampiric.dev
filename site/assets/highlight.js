// The site ships these small grammars with the offline examples too.
;(() => {
  // Earlier rules win ties, so punctuation within comments and quotes stays intact.
  function grammar(rules) {
    return new RegExp(Object.entries(rules)
      .map(([name, pattern]) => '(?<' + name + '>' + pattern.source + ')')
      .join('|'), 'gm')
  }

  const string = /"(?:\\.|[^"\\\n])*"|'(?:\\.|[^'\\\n])*'/
  const value = /\b(?:true|false|null|[0-9]+(?:\.[0-9]+)?)\b/
  const languages = {
    blood: grammar({
      comment: /\/\/[^\n]*|\/\*[\s\S]*?\*\//,
      string,
      keyword: /\b(?:namespace|import|pub|priv|fn|needs|fails|test|provide|assert|let|if|else|return|for|in|while|try|match|struct|enum|const|mut|as|break|continue)\b/,
      value,
      type: /\b(?:bool|str|[iuf]\d+|std|sys|[A-Z]\w*)\b/,
      call: /\b[a-z_]\w*(?=\s*\()/,
      operator: /->|=>|[=<>!&|+*/?-]+/
    }),
    shell: grammar({
      comment: /#[^\n]*/,
      string,
      variable: /\$(?:\w+|\{[^}]*\})|\b\w+(?==)/,
      call: /^[.\w/-]+(?=\s|$)|\b(?:vamp|blood|git|cd|mkdir|mktemp|mix|npm|go|cargo|bundle|curl|export)\b/,
      keyword: /--?[a-zA-Z][\w-]*|&&|[|=]/,
      value,
      type: /\b(?:str|bool|[iuf]\d+)\b/,
      path: /(?:https?:\/\/|github:|\.{0,2}\/)[^\s"']+|[\w.-]+(?:\/[\w.-]+)+/,
      argument: /[\w.-]+/
    }),
    output: grammar({
      keyword: /\b(?:GET|POST|PATCH|PUT|DELETE|HEAD|Draft|FAIL)\b/,
      call: /\b(?:Published|PASS|OK)\b/,
      path: /\/[\w./-]*/,
      value
    }),
    js: grammar({string, keyword: /\b(?:import|from|as|const|export)\b/, value}),
    html: grammar({
      comment: /<!--[\s\S]*?-->/,
      string,
      keyword: /<\/?[\w:-]+|\/?>/,
      call: /[\w:-]+(?=\s*=)/
    }),
    css: grammar({
      comment: /\/\*[\s\S]*?\*\//,
      string,
      value: /#[\da-fA-F]{3,8}\b|-?\d+(?:\.\d+)?(?:[a-z]+|%)?/,
      type: /[\w-]+(?=\s*:)/,
      call: /[.#][\w-]+|[\w-]+(?=\()/,
      keyword: /@[\w-]+|--[\w-]+/
    })
  }

  function infer(source) {
    if (/^(?:GET|POST|PATCH|PUT|DELETE|HEAD) |^(?:Draft|Published)\s/.test(source)) return 'output'
    if (/^(?:fn |pub fn |test |needs\b|provide\b|&& )|\w+\(/.test(source)) return 'blood'
    if (/^(?:vamp|blood|git|npm|cd|MIX_ENV=prod|go|cargo|bundle|curl|export|taskset|oha)(?:\s|$)/.test(source)) return 'shell'
    if (/^<[\w/]/.test(source)) return 'html'
    if (/^\d{3}(?:$| != )/.test(source)) return 'output'
    return 'text'
  }

  function highlightCode(code) {
    const source = code.textContent
    const lang = code.dataset.lang || code.closest('pre')?.dataset.lang || infer(source.trim())
    const pattern = languages[lang]
    if (!pattern) return

    // Use text nodes even for HTML snippets. Copy buttons read the original textContent.
    const content = document.createDocumentFragment()
    let start = 0
    for (const match of source.matchAll(pattern)) {
      if (match.index > start) content.append(source.slice(start, match.index))
      const token = document.createElement('span')
      token.className = 'hl-' + Object.keys(match.groups).find(key => match.groups[key] !== undefined)
      token.textContent = match[0]
      content.append(token)
      start = match.index + match[0].length
    }
    content.append(source.slice(start))
    code.replaceChildren(content)
  }

  window.highlightCode = highlightCode
  document.querySelectorAll('code, pre[data-lang]').forEach(code => {
    if (!code.querySelector('code')) highlightCode(code)
  })
})()
