<script>
  // Courbes temporelles : series = [{ n, c, v: [..] }], x = libellés. Un seul axe, curseur et infobulle.
  import { T } from './tip.svelte.js'
  let { x, series, f = (v) => v, min = 0, max = null, h = 190, fx = (s) => s } = $props()
  let w = $state(600), hover = $state(-1)
  const B = 24, TP = 10
  let R = $derived(series.length > 1 ? 14 + 6.6 * Math.max(...series.map((s) => s.n.length)) : 17)
  let top = $derived(max ?? (Math.max(...series.flatMap((s) => s.v.filter((v) => v != null))) * 1.08 || 1))
  let X = $derived((i) => L + (i * (w - L - R)) / Math.max(1, x.length - 1))
  let Y = $derived((v) => TP + (h - TP - B) * (1 - (v - min) / (top - min)))
  let path = $derived((v) => { let d = '', on = false; v.forEach((q, i) => { if (q == null) { on = false; return } d += `${on ? 'L' : 'M'}${X(i).toFixed(1)} ${Y(q).toFixed(1)}`; on = true }); return d })
  let ticks = $derived.by(() => { const s = (top - min) / 4, p = 10 ** Math.floor(Math.log10(s)), st = [1, 2, 2.5, 5, 10].find((m) => m * p >= s) * p; const o = []; for (let v = Math.ceil(min / st) * st; v <= top + 1e-9; v += st) o.push(+v.toFixed(6)); return o })
  // Étiquettes de fin : écartées si elles se chevauchent.
  let ends = $derived.by(() => { const e = series.map((s) => ({ n: s.n, y: Y(s.v.findLast((v) => v != null) ?? min) })).sort((a, b) => a.y - b.y); for (let i = 1; i < e.length; i++) if (e[i].y - e[i - 1].y < 12) e[i].y = e[i - 1].y + 12; return e })
  // Marge de gauche : 40, plus si les graduations sont longues.
  let L = $derived(Math.max(40, 12 + 6.4 * Math.max(...ticks.map((t) => String(f(t)).length))))
  let every = $derived(Math.ceil(x.length / Math.max(2, Math.floor(w / 90))))
  function move(e) { const r = e.currentTarget.getBoundingClientRect(); const i = Math.max(0, Math.min(x.length - 1, Math.round(((e.clientX - r.left - L) / (w - L - R)) * (x.length - 1)))); hover = i; T.on = true; T.x = e.clientX; T.y = e.clientY; T.c = { t: fx(x[i]), l: series.filter((s) => s.v[i] != null).map((s) => `${s.n} : ${f(s.v[i])}`) } }
  const out = () => { hover = -1; T.on = false }
</script>
<div bind:clientWidth={w}>
  <svg width={w} height={h} role="img" aria-label={series.map((s) => s.n).join(', ')} onpointermove={move} onpointerleave={out}>
    {#each ticks as t}<line x1={L} x2={w - R} y1={Y(t)} y2={Y(t)} class="gr" /><text x={L - 7} y={Y(t) + 4} text-anchor="end">{f(t)}</text>{/each}
    {#each x as l, i}{#if i % every === 0}<text x={X(i)} y={h - 6} text-anchor="middle">{fx(l)}</text>{/if}{/each}
    {#if hover >= 0}<line x1={X(hover)} x2={X(hover)} y1={TP} y2={h - B} class="cur" />{/if}
    {#each series as s}<path d={path(s.v)} stroke={s.c} />{#if hover >= 0 && s.v[hover] != null}<circle cx={X(hover)} cy={Y(s.v[hover])} r="4.5" fill={s.c} />{/if}{/each}
    {#if series.length > 1}{#each ends as e}<text x={w - R + 6} y={e.y + 4} class="end">{e.n}</text>{/each}{/if}
  </svg>
</div>
<style>
  svg { display: block; } path { fill: none; stroke-width: 2; stroke-linejoin: round; stroke-linecap: round; } .gr { stroke: var(--line2); } .cur { stroke: var(--ink2); } circle { stroke: var(--surface); stroke-width: 2; }
  text { font-size: 11px; fill: var(--ink2); } .end { font-weight: 600; fill: var(--ink); }
</style>
