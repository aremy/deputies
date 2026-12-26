<script>
  // Nuage de points de deux variables, avec la médiane par tranche de dixième pour voir la tendance.
  import { G } from '../lib/store.svelte.js'
  import { VARS } from '../lib/correlations.js'
  import { tip } from './tip.svelte.js'
  let { pts, a, b } = $props()
  let w = $state(640)
  const bas = (t) => t[0].toLowerCase() + t.slice(1)
  const h = 380, L = 62, B = 34
  // Échelle logarithmique quand quelques valeurs écrasent toutes les autres.
  const axe = (v, lo, hi) => {
    const s = v.toSorted((p, q) => p - q), mn = Math.min(0, s[0]) < 0 ? s[0] : s[0] > .5 * s.at(-1) || s[0] > 15 ? s[0] : 0, mx = s.at(-1) || 1, log = mn === 0 && mx > 12 * Math.max(s[s.length >> 1], .5) && mx > 20
    const t = log ? Math.log1p : (x) => x, d = t(mx) - t(mn) || 1, pas = 10 ** Math.floor(Math.log10(mx - mn || 1)), u = [.2, .25, .5, 1, 2, 2.5].map((z) => z * pas).find((z) => (mx - mn) / z <= 6 && (Number.isInteger(z) || mx < 10)) ?? pas
    const T = log ? [0, 1, 10, 100, 1e3, 1e4, 1e5, 1e6, 1e7, 1e8].filter((z) => z <= mx) : Array.from({ length: 9 }, (_, i) => Math.ceil(mn / u) * u + i * u).filter((z) => z <= mx)
    return { f: (x) => lo + ((t(x) - t(mn)) / d) * (hi - lo), T, log }
  }
  let X = $derived(axe(pts.map((p) => p.a), L, w - 12)), Y = $derived(axe(pts.map((p) => p.b), h - B, 10))
  const med = (l) => l.toSorted((p, q) => p - q)[l.length >> 1]
  let ligne = $derived.by(() => { const s = pts.toSorted((p, q) => p.a - q.a), n = 8; return Array.from({ length: n }, (_, i) => s.slice(Math.floor((i * s.length) / n), Math.floor(((i + 1) * s.length) / n))).filter((l) => l.length).map((l) => [X.f(med(l.map((p) => p.a))), Y.f(med(l.map((p) => p.b)))]) })
</script>
<div bind:clientWidth={w}>
  <svg viewBox="0 0 {w} {h}" width="100%" height={h} role="img" aria-label="{VARS[a].s} et {VARS[b].s}, un point par député">
    {#each Y.T as t}<line x1={L} x2={w - 12} y1={Y.f(t)} y2={Y.f(t)} /><text x={L - 7} y={Y.f(t) + 4} text-anchor="end">{VARS[b].f(t)}</text>{/each}
    {#each X.T as t, i}{#if w > 480 || i % 2 === 0}<text x={X.f(t)} y={h - B + 18} text-anchor="middle">{VARS[a].f(t)}</text>{/if}{/each}
    {#each pts as p (p.x.id)}<a href="#/depute/{p.x.id}" tabindex="-1" aria-label={p.x.n}><circle cx={X.f(p.a)} cy={Y.f(p.b)} r="4.2" fill={G[p.x.g].c} {@attach tip({ t: `${p.x.n} (${p.x.g})`, l: [`${VARS[a].s} : ${VARS[a].f(p.a)}`, `${VARS[b].s} : ${VARS[b].f(p.b)}`] })} /></a>{/each}
    <polyline points={ligne.map((p) => p.join(',')).join(' ')} />
  </svg>
</div>
<p class="note">Vertical : {bas(VARS[b].s)}{Y.log ? ' (échelle logarithmique)' : ''}. Horizontal : {bas(VARS[a].s)}{X.log ? ' (échelle logarithmique)' : ''}. Un point par député, à la couleur de son groupe. Trait noir : valeur médiane par tranche de députés.</p>
<style>
  svg { display: block; } line { stroke: var(--line2); } text { font-size: 11.5px; fill: var(--ink2); } circle { fill-opacity: .55; stroke: #fff; stroke-width: .8; } circle:hover { fill-opacity: 1; } polyline { fill: none; stroke: var(--ink); stroke-width: 2.5; stroke-linejoin: round; pointer-events: none; }
</style>
