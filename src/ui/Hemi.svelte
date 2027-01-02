<script>
  // Hémicycle : un point par parlementaire en exercice. La disposition par groupe est schématique, pas le plan réel des places.
  import { app, G, ORDER } from '../lib/store.svelte.js'
  import { tip } from './tip.svelte.js'
  let { fill = (x) => ({ c: G[x.g].c }), info = (x) => [], label = "Hémicycle", list = null, ordre = ORDER, rangs = 11, lien = '#/depute/' } = $props()
  const W = 1000, H = 520
  let seats = $derived.by(() => {
    const deps = (list ?? app.deps.filter((x) => x.actif)).slice().sort((a, b) => G[a.g].k - G[b.g].k || (+a.place || 999) - (+b.place || 999))
    const n = deps.length, radii = Array.from({ length: rangs }, (_, i) => 480 - (rangs - 1 - i) * 29)
    const tot = radii.reduce((a, b) => a + b, 0)
    let counts = radii.map((r) => Math.round((n * r) / tot))
    counts[rangs - 1] += n - counts.reduce((a, b) => a + b, 0)
    const pts = []
    radii.forEach((r, i) => { for (let k = 0; k < counts[i]; k++) { const a = Math.PI - (Math.PI * (k + .5)) / counts[i]; pts.push({ a, x: W / 2 + r * Math.cos(a), y: H - 12 - r * Math.sin(a) }) } })
    pts.sort((p, q) => q.a - p.a)
    return deps.map((d, i) => ({ d, ...pts[i] }))
  })
  let mids = $derived(ordre.map((g) => { const s = seats.filter((p) => p.d.g === g); if (s.length < 9) return null; const a = s.reduce((t, p) => t + p.a, 0) / s.length; return { g, x: W / 2 + (516 + 3 * Math.max(0, g.length - 4) * 6) * Math.cos(a), y: H - 12 - 512 * Math.sin(a) } }).filter(Boolean))
</script>
<svg viewBox={rangs < 11 ? '-84 -22 1136 540' : '-44 -22 1088 540'} role="img" aria-label={label}>
  {#each mids as m}<text x={m.x} y={m.y} text-anchor="middle" class="lab">{m.g}</text>{/each}
  {#each seats as p (p.d.id)}
    {const f = $derived(fill(p.d))}
    <a href="{lien}{p.d.id}" tabindex="-1" aria-hidden="true">
      <circle cx={p.x} cy={p.y} r={f.r ?? 10.2} fill={f.h ? 'transparent' : f.c} stroke={f.c} stroke-width={f.h ? 1.6 : 0} opacity={f.o ?? 1} {@attach tip(() => ({ t: `${p.d.n} (${p.d.g})`, l: info(p.d) }))} />
    </a>
  {/each}
</svg>
<style>
  svg { width: 100%; height: auto; display: block; } circle { transition: fill .3s, opacity .3s; cursor: pointer; } a:hover circle { stroke: var(--ink); stroke-width: 2.5; }
  .lab { font: 600 17px var(--text); fill: var(--hl, var(--ink2)); }
</style>
