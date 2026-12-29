"""Render the benchmarks page blocks from the recorded sweep CSV and JSON.

Every displayed figure is derived from benchmarks/http/results so the page
cannot drift from the recorded medians or response totals.
"""
from html import escape
import csv
import json
import math
from pathlib import Path
import statistics

FRAMEWORKS = ['vampiric', 'express', 'phoenix', 'rails', 'rust', 'next', 'go']
LABELS = {
    'vampiric': 'Vampiric',
    'express': 'Express',
    'phoenix': 'Phoenix',
    'rails': 'Rails',
    'rust': 'Axum (Rust)',
    'next': 'Next.js',
    'go': 'Go',
}
COLORS = {
    'vampiric': '#BD93F9',
    'express': '#50FA7B',
    'phoenix': '#FF79C6',
    'rails': '#FFB86C',
    'rust': '#FF5555',
    'next': '#8BE9FD',
    'go': '#00ADD8',
}
CONCURRENCIES = [10, 25, 50, 100, 200]
TARGETS = ['json', 'html']


def grouped(value):
    return f'{int(round(value)):,}'


def compact(value):
    if value >= 1_000_000:
        return f'{value / 1_000_000:.2f}M'
    if value >= 100_000:
        return f'{value / 1_000:.0f}k'
    if value >= 1_000:
        return f'{value / 1_000:.1f}k'
    return f'{value:.0f}'


def nice_max(value):
    if value <= 0:
        return 1.0
    magnitude = 10 ** int(math.floor(math.log10(value)))
    step = magnitude / 2
    scaled = value / step
    for mult in (1, 2, 2.5, 4, 5, 8, 10):
        if scaled <= mult:
            return step * mult
    return magnitude * 10


def load_data(root: Path):
    with open(root / 'benchmarks/http/results/summary.csv', newline='', encoding='utf-8') as fh:
        rows = list(csv.DictReader(fh))
    cells = {}
    for row in rows:
        key = (row['target'], row['framework'], int(row['concurrency']))
        cells[key] = {
            'rps': float(row['median_rps']),
            'p50': float(row['median_p50_ms']),
            'p95': float(row['median_p95_ms']),
            'p99': float(row['median_p99_ms']),
            'errors': int(row['errors']),
        }
    meta = json.loads((root / 'benchmarks/http/results/latest.json').read_text(encoding='utf-8'))
    expected = {(t, f, c) for t in TARGETS for f in FRAMEWORKS for c in CONCURRENCIES}
    if set(cells) != expected:
        raise SystemExit(f'HTTP summary shape mismatch: expected {len(expected)} cells, got {len(cells)}')
    return cells, meta


def ratio_stats(cells, other):
    ratios = []
    wins = 0
    for t in TARGETS:
        for c in CONCURRENCIES:
            v = cells[(t, 'vampiric', c)]['rps']
            o = cells[(t, other, c)]['rps']
            ratios.append(v / o if o else 0.0)
            if v > o:
                wins += 1
    return {'wins': wins, 'median': statistics.median(ratios), 'best': max(ratios)}


def line_chart_svg(cells, target):
    w, h, left, right, top, bottom = 560, 300, 58, 20, 24, 42
    pw, ph = w - left - right, h - top - bottom
    top_y = nice_max(max(cells[(target, f, c)]['rps'] for f in FRAMEWORKS for c in CONCURRENCIES))
    parts = [
        f'<svg class="blab-svg" viewBox="0 0 {w} {h}" role="img" aria-labelledby="blab-svg-{target}">',
        f'<title id="blab-svg-{target}">/{target} median requests per second from c={CONCURRENCIES[0]} to c={CONCURRENCIES[-1]}; Vampiric highlighted in lilac</title>',
        f'<defs><linearGradient id="blab-area-{target}" x1="0" y1="0" x2="0" y2="1">'
        '<stop offset="0%" stop-color="#BD93F9" stop-opacity="0.32"/>'
        '<stop offset="100%" stop-color="#BD93F9" stop-opacity="0"/></linearGradient></defs>',
    ]
    for i in range(5):
        frac = i / 4
        y = top + ph - frac * ph
        val = top_y * frac
        opacity = '0.55' if i == 0 else '0.22'
        parts.append(f'<line x1="{left}" y1="{y:.1f}" x2="{w - right}" y2="{y:.1f}" stroke="#44475A" stroke-width="1" opacity="{opacity}"/>')
        parts.append(f'<text x="{left - 10}" y="{y + 4:.1f}" text-anchor="end" font-size="11" fill="#b8b3ca">{escape(compact(val))}</text>')
    for idx, c in enumerate(CONCURRENCIES):
        x = left + idx * pw / (len(CONCURRENCIES) - 1)
        parts.append(f'<line x1="{x:.1f}" y1="{top}" x2="{x:.1f}" y2="{top + ph}" stroke="#44475A" stroke-width="1" opacity="0.16"/>')
        parts.append(f'<text x="{x:.1f}" y="{h - 14}" text-anchor="middle" font-size="11" fill="#b8b3ca">{c} clients</text>')

    def coords(fw):
        pts = []
        for idx, c in enumerate(CONCURRENCIES):
            x = left + idx * pw / (len(CONCURRENCIES) - 1)
            y = top + ph - (cells[(target, fw, c)]['rps'] / top_y) * ph
            pts.append((x, y))
        return pts

    ordered = sorted([f for f in FRAMEWORKS if f != 'vampiric'], key=lambda f: cells[(target, f, CONCURRENCIES[-1])]['rps']) + ['vampiric']
    vamp_pts = coords('vampiric')
    area_points = ' '.join(f'{x:.1f},{y:.1f}' for x, y in ([(vamp_pts[0][0], top + ph)] + vamp_pts + [(vamp_pts[-1][0], top + ph)]))
    parts.append(f'<polygon class="blab-area" points="{area_points}" fill="url(#blab-area-{target})"/>')
    for order_idx, fw in enumerate(ordered):
        pts = coords(fw)
        length = sum(math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]) for i in range(len(pts) - 1))
        point_str = ' '.join(f'{x:.1f},{y:.1f}' for x, y in pts)
        is_v = fw == 'vampiric'
        delay = f'{order_idx * 90 + (250 if is_v else 0)}ms'
        cls = 'blab-line is-vamp-line' if is_v else 'blab-line'
        width = '3.6' if is_v else '2.1'
        parts.append(
            f'<polyline class="{cls}" style="--len:{length:.1f};--d:{delay}" '
            f'points="{point_str}" fill="none" stroke="{COLORS[fw]}" stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round"/>'
        )
        for p_idx, (x, y) in enumerate(pts):
            r = '5' if is_v else '3.5'
            d = f'{order_idx * 90 + 200 + p_idx * 80}ms'
            parts.append(f'<circle class="blab-dot" style="--d:{d}" cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{COLORS[fw]}" stroke="#171521" stroke-width="2"/>')
    parts.append('</svg>')
    return ''.join(parts)


def legend_html():
    items = ''.join(
        f'<span class="blab-legend-item"><i style="background:{COLORS[f]}"></i>{escape(LABELS[f])}</span>'
        for f in FRAMEWORKS
    )
    return f'<div class="blab-legend">{items}</div>'


def build_bench_sections(root: Path):
    cells, meta = load_data(root)
    cfg = meta['config']
    host = meta['host']
    runs = meta['runs']
    total_reqs = sum(r['requests'] for r in runs)
    total_errors = sum(r['errors'] for r in runs)
    total_samples = len(runs)
    loads = [float(r.get('load_1m', 0.0)) for r in runs]
    avg_load = sum(loads) / len(loads) if loads else 0.0
    peak_load = max(loads) if loads else 0.0
    rounds = cfg['rounds']
    duration_s = cfg['duration_s']
    warmup_s = cfg['warmup_s']
    high_c = max(CONCURRENCIES)

    stats = {fw: ratio_stats(cells, fw) for fw in ('express', 'phoenix', 'go', 'rust')}

    peak_pair = max(((t, c) for t in TARGETS for c in CONCURRENCIES), key=lambda tc: cells[(tc[0], 'vampiric', tc[1])]['rps'])
    peak_rps = cells[(peak_pair[0], 'vampiric', peak_pair[1])]['rps']
    vamp_p95s = [cells[(t, 'vampiric', c)]['p95'] for t in TARGETS for c in CONCURRENCIES]
    avg_p95 = sum(vamp_p95s) / len(vamp_p95s)

    def rps(t, f, c):
        return cells[(t, f, c)]['rps']

    hero = f'''
<section class="blab-hero" aria-labelledby="blab-title">
  <div class="blab-aurora a1" aria-hidden="true"></div>
  <div class="blab-aurora a2" aria-hidden="true"></div>
  <div class="blab-grid-bg" aria-hidden="true"></div>
  <div class="blab-hero-inner">
    <div class="blab-eyebrow"><span class="blab-live-dot" aria-hidden="true"></span> Benchmark lab · Measured on Blood 0.0.24 · {escape(str(cfg['oha_version']))}</div>
    <h1 id="blab-title">How fast is <span class="blab-grad-text">Vampiric?</span></h1>
    <p class="blab-lede">We compared seven web servers on the same computer. Each returned the same small response, either 27 bytes of JSON or 128 bytes of HTML. This measures server speed without database queries or connection encryption. A full app has more work to do.</p>
    <div class="blab-hero-actions">
      <a class="button primary" href="#performance">Compare servers @icon(arrow)</a>
      <a class="button" href="/benchmarks/report/">Open the full report @icon(external)</a>
    </div>
    <div class="blab-kpis">
      <div class="blab-kpi" style="--d:0ms">
        <span class="blab-kpi-label">Best Vampiric result</span>
        <strong>{grouped(peak_rps)}</strong>
        <span class="blab-kpi-sub">req/s · <code>/{peak_pair[0]}</code> · {peak_pair[1]} clients</span>
      </div>
      <div class="blab-kpi" style="--d:90ms">
        <span class="blab-kpi-label">Vampiric vs Express</span>
        <strong>{stats['express']['median']:.2f}×</strong>
        <span class="blab-kpi-sub">median ratio · led {stats['express']['wins']}/10 points</span>
      </div>
      <div class="blab-kpi" style="--d:180ms">
        <span class="blab-kpi-label">Vampiric vs Phoenix</span>
        <strong>{stats['phoenix']['median']:.2f}×</strong>
        <span class="blab-kpi-sub">median ratio · led {stats['phoenix']['wins']}/10 points</span>
      </div>
      <div class="blab-kpi is-clean" style="--d:270ms">
        <span class="blab-kpi-label">Requests measured</span>
        <strong>{grouped(total_reqs)}</strong>
        <span class="blab-kpi-sub"><b>{total_errors} errors</b> across {total_samples} timed runs</span>
      </div>
    </div>
    <p class="blab-hero-note">Recorded {escape(str(meta['generated_at']))} · {escape(str(host['cpu']))} · median of {rounds} runs per test, each with a fresh server.</p>
  </div>
</section>'''

    narrative = (
        f"Across the ten median points, Vampiric led Express on <strong>{stats['express']['wins']}/10</strong>, "
        f"Phoenix on <strong>{stats['phoenix']['wins']}/10</strong>, Go on <strong>{stats['go']['wins']}/10</strong> and "
        f"Axum (Rust) on <strong>{stats['rust']['wins']}/10</strong>. Every framework returned the exact same 27-byte JSON "
        f"and 128-byte HTML bodies, checked before timing, with <strong>{grouped(total_reqs)}</strong> timed responses "
        f"and <strong>{total_errors}</strong> errors. This was a shared host (mean 1-minute load {avg_load:.1f}, peak {peak_load:.1f}), "
        f"so read the within-run comparisons and scope boundaries together."
    )

    panels = []
    for t in TARGETS:
        for c in CONCURRENCIES:
            ordered = sorted(FRAMEWORKS, key=lambda f: rps(t, f, c), reverse=True)
            leader = ordered[0]
            leader_rps = rps(t, leader, c)
            vamp_rps = rps(t, 'vampiric', c)
            rank = ordered.index('vampiric') + 1
            chips = []
            for other in ('express', 'phoenix', 'go', 'rust'):
                ratio = vamp_rps / rps(t, other, c)
                cls = 'up' if ratio >= 1.0 else 'down'
                chips.append(
                    f'<span class="blab-cmp-chip {cls}">vs {escape(LABELS[other])} <b>{ratio:.2f}×</b></span>'
                )
            rank_cls = 'blab-rank-pill top' if rank == 1 else 'blab-rank-pill'
            bars = []
            for idx, fw in enumerate(ordered):
                val = rps(t, fw, c)
                pct = (val / leader_rps * 100) if leader_rps else 0
                is_v = fw == 'vampiric'
                is_leader = fw == leader
                rel = 'Reference' if is_v else f'Vampiric handles <b>{vamp_rps / val:.2f}×</b> as many requests'
                tags = '<span class="bbar-tag leader">Leader</span>' if is_leader else ''
                row_cls = 'bbar-row is-vamp' if is_v else 'bbar-row'
                fill_cls = 'bbar-fill is-vamp' if is_v else 'bbar-fill'
                style_color = '' if is_v else f' background:{COLORS[fw]};'
                bars.append(
                    f'<div class="{row_cls}" style="--d:{idx * 65}ms">'
                    f'<div class="bbar-meta"><span class="bbar-rank">#{idx + 1}</span><i class="bbar-dot" aria-hidden="true" style="background:{COLORS[fw]}"></i>'
                    f'<span class="bbar-name">{escape(LABELS[fw])}</span>{tags}</div>'
                    f'<div class="bbar-track" aria-hidden="true"><div class="{fill_cls}" style="width:{pct:.2f}%;{style_color}"></div></div>'
                    f'<div class="bbar-val"><strong>{grouped(val)} req/s</strong><span>{rel}</span></div>'
                    f'</div>'
                )
            panels.append(
                f'<section class="bchart" data-ep="{t}" data-c="{c}" aria-label="/{t} at {c} concurrent clients">'
                f'<div class="bchart-head"><div><h3><code>/{t}</code> · {c} concurrent clients</h3>'
                f'<p>Median requests per second · bars scaled to leader ({grouped(leader_rps)} req/s)</p></div>'
                f'<div class="bchart-vamp"><span class="{rank_cls}">Vampiric rank #{rank} of 7</span>'
                f'<strong>{grouped(vamp_rps)}</strong><span>req/s</span></div></div>'
                f'<div class="blab-chips">{"".join(chips)}</div>'
                f'<div class="bbar-list">{"".join(bars)}</div>'
                f'<p class="bchart-foot">Each multiplier divides Vampiric’s requests per second by the other server’s at the same client count.</p>'
                f'</section>'
            )

    ep_fs = (
        '<fieldset class="blab-fieldset blab-ep-field"><legend class="blab-sr">Benchmark endpoint</legend>'
        '<input class="blab-sr" type="radio" name="blab-ep" id="blab-ep-json" checked>'
        '<label for="blab-ep-json"><code>/json</code><span>27-byte JSON</span></label>'
        '<input class="blab-sr" type="radio" name="blab-ep" id="blab-ep-html">'
        '<label for="blab-ep-html"><code>/html</code><span>128-byte HTML</span></label>'
        '</fieldset>'
    )
    c_labels = ''.join(
        f'<input class="blab-sr" type="radio" name="blab-c" id="blab-c-{c}"{" checked" if c == high_c else ""}>'
        f'<label for="blab-c-{c}">{c}</label>'
        for c in CONCURRENCIES
    )
    c_fs = (
        '<fieldset class="blab-fieldset blab-c-field"><legend class="blab-sr">Concurrent keep-alive clients</legend>'
        f'<span class="blab-field-caption" aria-hidden="true">Clients</span>{c_labels}</fieldset>'
    )
    interactive = (
        '<div class="blab-deck">'
        f'<div class="blab-toolbar">{ep_fs}{c_fs}</div>'
        f'<div class="blab-panels">{"".join(panels)}</div>'
        '<p class="blab-deck-note">Each value is the median of three runs with fresh server processes. Use Tab to select a control group and the arrow keys to change the selection.</p>'
        '</div>'
    )

    charts = (
        '<div class="blab-charts-wrap">'
        '<div class="blab-charts-head"><h3>What happens as more clients connect?</h3><span>Higher line = more requests/s</span></div>'
        + legend_html()
        + '<div class="blab-svg-grid">'
        f'<div class="blab-svg-card"><h4>JSON · <code>/json</code></h4>{line_chart_svg(cells, "json")}</div>'
        f'<div class="blab-svg-card"><h4>HTML · <code>/html</code></h4>{line_chart_svg(cells, "html")}</div>'
        + '</div></div>'
    )

    server_desc = {fw['id']: fw['server'] for fw in meta['frameworks']}
    cards = []
    for fw in ('express', 'phoenix', 'go', 'rust'):
        st = stats[fw]
        dot_rows = []
        for t in TARGETS:
            dots = ''.join(
                f'<i class="{"won" if rps(t, "vampiric", c) > rps(t, fw, c) else "lost"}" style="--d:{i * 55}ms"></i>'
                for i, c in enumerate(CONCURRENCIES)
            )
            dot_rows.append(f'<div class="blab-dots-row"><span>/{t}</span><div class="blab-dots" aria-hidden="true">{dots}</div></div>')
        cards.append(
            '<article class="blab-score-card">'
            f'<div class="blab-score-top"><span class="bbar-dot" aria-hidden="true" style="background:{COLORS[fw]}"></span><h3>Vampiric vs {escape(LABELS[fw])}</h3></div>'
            f'<p class="blab-score-desc">{escape(server_desc.get(fw, ""))}</p>'
            f'<div class="blab-score-nums"><strong>{st["median"]:.2f}×</strong><span>median throughput ratio<br>best {st["best"]:.2f}× · led <b>{st["wins"]}/10</b> points</span></div>'
            + ''.join(dot_rows)
            + '<p class="blab-dots-key"><span><i class="won"></i> Vampiric ahead</span><span><i class="lost"></i> Rival ahead</span></p>'
            + '</article>'
        )
    scorecards = (
        '<div class="blab-subsection">'
        '<div class="blab-charts-head"><h3>Head-to-head scorecards</h3><span>Ratio = Vampiric req/s ÷ rival req/s per point</span></div>'
        f'<div class="blab-score-grid">{"".join(cards)}</div></div>'
    )

    lat_rows = []
    sorted_lat = sorted(FRAMEWORKS, key=lambda f: cells[('json', f, high_c)]['p95'] + cells[('html', f, high_c)]['p95'])
    for f in sorted_lat:
        cls = ' class="is-vamp-row"' if f == 'vampiric' else ''
        pj, ph = cells[('json', f, high_c)], cells[('html', f, high_c)]
        lat_rows.append(
            f'<tr{cls}><td><i class="bbar-dot" aria-hidden="true" style="background:{COLORS[f]}"></i> {escape(LABELS[f])}</td>'
            f'<td>{pj["p50"]:.2f}</td><td><strong>{pj["p95"]:.2f}</strong></td><td>{pj["p99"]:.2f}</td>'
            f'<td>{ph["p50"]:.2f}</td><td><strong>{ph["p95"]:.2f}</strong></td><td>{ph["p99"]:.2f}</td></tr>'
        )
    latency = f'''
<div class="blab-subsection">
  <div class="blab-charts-head"><h3>Response times with {high_c} clients</h3><span>Median milliseconds · lower is better</span></div>
  <p class="blab-lat-note">The p95 column shows how long it took 95% of requests to finish. Across the ten tests, Vampiric’s p95 ranges from <strong>{min(vamp_p95s):.2f} ms</strong> to <strong>{max(vamp_p95s):.2f} ms</strong> (mean {avg_p95:.2f} ms), with p99 at {high_c} clients of {cells[('json', 'vampiric', high_c)]['p99']:.2f} ms (JSON) and {cells[('html', 'vampiric', high_c)]['p99']:.2f} ms (HTML).</p>
  <div class="blab-tablewrap"><table class="blab-table lat">
    <thead><tr><th rowspan="2" scope="col">Framework</th><th colspan="3" scope="colgroup">JSON · /json</th><th colspan="3" scope="colgroup">HTML · /html</th></tr>
    <tr><th scope="col">p50</th><th scope="col">p95</th><th scope="col">p99</th><th scope="col">p50</th><th scope="col">p95</th><th scope="col">p99</th></tr></thead>
    <tbody>{"".join(lat_rows)}</tbody>
  </table></div>
</div>'''

    full_rows = []
    for t in TARGETS:
        for c in CONCURRENCIES:
            leader = max(FRAMEWORKS, key=lambda f: rps(t, f, c))
            vals = []
            for f in FRAMEWORKS:
                v = grouped(rps(t, f, c))
                vals.append(f'<td><strong>{v}</strong></td>' if f == leader else f'<td>{v}</td>')
            full_rows.append(
                f'<tr><td><code>/{t}</code></td><td>{c}</td>{"".join(vals)}'
                f'<td>{cells[(t, "vampiric", c)]["p95"]:.2f}</td><td>{cells[(t, "vampiric", c)]["p99"]:.2f}</td></tr>'
            )
    ths = ''.join(f'<th scope="col">{escape(LABELS[f])}</th>' for f in FRAMEWORKS)
    table = (
        '<details class="blab-details"><summary>Full median table · all 7 servers, all 10 points</summary>'
        '<div class="blab-tablewrap"><table class="blab-table full">'
        f'<thead><tr><th scope="col">Endpoint</th><th scope="col">Clients</th>{ths}<th scope="col">Vamp p95 ms</th><th scope="col">Vamp p99 ms</th></tr></thead>'
        f'<tbody>{"".join(full_rows)}</tbody></table></div>'
        '<p>Bold marks the highest median at that connection count. Percentiles for every rival are in the <a href="/benchmarks/results/summary.csv">CSV download</a>.</p></details>'
    )

    method = f'''
<section class="blab-section" id="method" aria-labelledby="blab-method-title">
  <div class="blab-section-head">
    <div class="eyebrow">Method &amp; boundaries</div>
    <h2 id="blab-method-title">How we ran the comparison</h2>
  </div>
  <div class="blab-method-grid">
    <div class="blab-method-card"><h3>Check the responses</h3><p>Before timing, the Blood harness checks <code>GET /json</code> (27 bytes, <code>application/json</code>), <code>GET /html</code> (128 bytes, <code>text/html; charset=utf-8</code>) and 404 on <code>/missing</code> over real HTTP/1.1. Vampiric’s startup event must report <code>"reactors":6</code>, never worker offload.</p></div>
    <div class="blab-method-card"><h3>{rounds} fresh rounds × {duration_s} s</h3><p>Each round starts a new server process, measures boot separately, warms for {warmup_s} s at c={cfg['warmup_concurrency']}, then measures c={', '.join(str(c) for c in CONCURRENCIES)} with <code>oha</code> ({cfg['worker_threads']} worker threads, keep-alive, rotated framework order).</p></div>
    <div class="blab-method-card"><h3>Same CPU budget</h3><p>Servers pinned with <code>taskset</code> to logical CPUs <code>{escape(str(cfg['server_cpus']))}</code> (4 fast physical cores + SMT). <code>oha</code> runs on <code>{escape(str(cfg['loadgen_cpus']))}</code>. Harness cgroup CPU weight {escape(str(host['cpu_weight']))} (default 100).</p></div>
    <div class="blab-method-card"><h3>What the numbers exclude</h3><p>Exploratory shared-host run (load averaged {avg_load:.1f}, peaked {peak_load:.1f}). No database, auth, assets, cookies, TLS or WAN latency. Express and Go send constant bodies; Axum and Vampiric encode typed JSON per request; Phoenix and Rails render templates. Not a database or language ranking.</p></div>
  </div>
  <p class="blab-links"><a href="/benchmarks/results/summary.csv">Summary CSV</a> · <a href="/benchmarks/results/latest.json">Run data (JSON)</a> · <a href="/benchmarks/report/">Full report</a> · <a href="/assets/http-samples-2026-12-27.zip">Raw samples (ZIP)</a> · <a href="https://github.com/maplepreneur/vampiric.dev/tree/main/benchmarks/http">Benchmark source on GitHub</a></p>
</section>'''

    return {
        '@bench_hero': hero,
        '@bench_narrative': narrative,
        '@bench_interactive': interactive + charts,
        '@bench_scorecards': scorecards,
        '@bench_latency': latency,
        '@bench_table': table,
        '@bench_method': method,
    }
