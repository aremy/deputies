<script>
  // Recettes → caisses → dépenses. Sélection : une recette, une caisse ou une dépense (sel = clé), suivie au prorata.
  import { CAISSES, dire } from '../lib/budget.js'
  import { tip } from './tip.svelte.js'
  let { c, u, sel = '', choisir } = $props()
  let w = $state(1000)
  const H = 640, NW = 11, PAD = 9
  let LG = $derived(w < 900 ? 168 : 232)
  const X = $derived({ r: LG, etat: w * 0.43, secu: w * 0.53, coll: w * 0.63, f: w - LG - NW })
  const val = (x) => dire(u, x, c, c.i)
  const fn = (f) => c.depenses[f].n

  let g = $derived.by(() => {
    const { K, F, R, V, sort } = c.flux
    const tot = R.reduce((a, r) => a + r.v, 0), k = (H - PAD * (R.length - 1)) / tot
    const col = (l, h) => { const t = l.reduce((a, x) => a + x.v * k, 0), pad = (h - t) / Math.max(1, l.length - 1); let y = 0; return Object.fromEntries(l.map((x) => { const o = [x.k, { ...x, y, h: Math.max(1, x.v * k), in: 0, out: 0 }]; y += x.v * k + pad; return o })) }
    const nr = col(R, H), nf = col(F.map((f) => ({ k: f, n: fn(f), v: c.depenses[f].s[c.i] })), H)
    const entree = Object.fromEntries(K.map((q) => [q, R.reduce((a, r) => a + r.c[q], 0) + V.filter((v) => v[1] === q).reduce((a, v) => a + v[2], 0)]))
    const nk = col(K.map((q) => ({ k: q, n: CAISSES[q].n, v: Math.max(entree[q], sort[q]) })), H)
    const liens = []
    const lier = (a, b, xa, xb, v, caisse, id) => { if (v <= 0) return; const e = v * k; liens.push({ id, a: a.k, b: b.k, v, e, c: caisse, d: trace(xa + NW, a.y + a.out + e / 2, xb, b.y + b.in + e / 2) }); a.out += e; b.in += e }
    for (const q of K) for (const r of R) lier(nr[r.k], nk[q], X.r, X[q], r.c[q], q, `${r.k}>${q}`)
    for (const [a, b, v] of V) lier(nk[a], nk[b], X[a], X[b], v, a, `${a}>${b}`)
    for (const q of K) for (const f of F) lier(nk[q], nf[f], X[q], X.f, c.depenses[f].c[q], q, `${q}>${f}`)
    return { nr, nk, nf, liens }
  })
  const trace = (x0, y0, x1, y1) => { const m = (x0 + x1) / 2; return `M${x0.toFixed(1)} ${y0.toFixed(1)}C${m.toFixed(1)} ${y0.toFixed(1)} ${m.toFixed(1)} ${y1.toFixed(1)} ${x1.toFixed(1)} ${y1.toFixed(1)}` }

  // Part de chaque lien concernée par la sélection (0 à 1).
  let parts = $derived.by(() => {
    if (!sel) return null
    const { K, F, R, V, M } = c.flux, p = {}
    const poser = (id, x, t) => { if (t > 0 && x > 0) p[id] = Math.min(1, x / t) }
    if (c.flux.M[sel]) {
      const m = M[sel], r = R.find((x) => x.k === sel)
      for (const q of K) { poser(`${sel}>${q}`, r.c[q], r.c[q]); F.forEach((f) => poser(`${q}>${f}`, m.f[f][K.indexOf(q)], c.depenses[f].c[q])) }
      m.par.forEach(([a, b, x], i) => poser(`${a}>${b}`, x, V[i][2]))
    } else if (c.depenses[sel]) {
      // À rebours : ce que chaque caisse consacre à cette fonction, directement ou par ses versements aux autres.
      const d = Object.fromEntries(K.map((q) => [q, c.depenses[sel].c[q] / c.flux.sort[q]])), z = { ...d }
      for (const [a, b, v] of V.toReversed()) { z[a] += (v * z[b]) / c.flux.sort[a]; }
      for (const q of K) { poser(`${q}>${sel}`, 1, 1); for (const r of R) poser(`${r.k}>${q}`, z[q], 1) }
      for (const [a, b] of V) poser(`${a}>${b}`, z[b], 1)
    } else for (const l of g.liens) if (l.a === sel || l.b === sel) p[l.id] = 1
    return p
  })
  const nom = (k) => g.nr[k]?.n ?? g.nk[k]?.n ?? g.nf[k]?.n
  const touche = (k) => !parts || k === sel || Object.keys(parts).some((id) => id.startsWith(k + '>') || id.endsWith('>' + k))
  const clavier = (e, k) => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); choisir(k) } }
  const info = (n, sens) => ({ t: n.n, l: [val(n.v), sel === n.k ? 'Cliquer pour tout revoir' : sens] })
</script>

<div class="large" bind:clientWidth={w}>
  <svg width={w} height={H + 30} role="group" aria-label="Des recettes aux dépenses publiques">
    <defs><pattern id="hach" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="6" height="6" fill="var(--accent)" /><path d="M0 0v6" stroke="#fff" stroke-width="3" opacity=".45" /></pattern></defs>
    <g class="t"><text x={X.r + NW} y="11" text-anchor="end">D'où vient l'argent</text><text x={X.secu + NW / 2} y="11" text-anchor="middle">Qui l'encaisse et le dépense</text><text x={X.f} y="11">À quoi il sert</text></g>
    <g transform="translate(0 26)">
      {#each g.liens as l (l.id)}
        <path class="l" d={l.d} stroke={CAISSES[l.c].c} stroke-width={Math.max(0.6, l.e)} opacity={parts ? 0.07 : 0.3} role="presentation" {@attach tip(() => ({ t: `${nom(l.a)} → ${nom(l.b)}`, l: [val(l.v)] }))} />
      {/each}
      {#if parts}{#each g.liens as l (l.id)}{#if parts[l.id]}<path class="l s" d={l.d} stroke={CAISSES[l.c].c} stroke-width={Math.max(0.8, l.e * parts[l.id])} opacity=".7" />{/if}{/each}{/if}
      {#each Object.values(g.nr) as n (n.k)}
        <g class={['n', { on: sel === n.k, off: !touche(n.k) }]} role="button" tabindex="0" aria-pressed={sel === n.k} aria-label="{n.n}, {val(n.v)}" onclick={() => choisir(n.k)} onkeydown={(e) => clavier(e, n.k)} {@attach tip(() => info(n, 'Cliquer pour voir à quoi elle sert'))}>
          <rect x="0" y={n.y - PAD / 2} width={LG + NW} height={n.h + PAD} fill="transparent" /><rect x={X.r} y={n.y} width={NW} height={n.h} fill={n.k === 'emprunt' ? 'url(#hach)' : 'var(--ink2)'} />
          {#if n.h > 30}<text class="v" x={X.r - 8} y={n.y + n.h / 2 + 12} text-anchor="end">{val(n.v)}</text>{/if}
          <text x={X.r - 8} y={n.y + n.h / 2 + (n.h > 30 ? -3 : 4)} text-anchor="end">{w < 900 && n.n.length > 24 ? n.n.slice(0, 22) + '…' : n.n}</text>
        </g>
      {/each}
      {#each Object.values(g.nf) as n (n.k)}
        <g class={['n', { on: sel === n.k, off: !touche(n.k) }]} role="button" tabindex="0" aria-pressed={sel === n.k} aria-label="{n.n}, {val(n.v)}" onclick={() => choisir(n.k)} onkeydown={(e) => clavier(e, n.k)} {@attach tip(() => info(n, "Cliquer pour voir d'où vient l'argent"))}>
          <rect x={X.f} y={n.y - PAD / 2} width={LG + NW} height={n.h + PAD} fill="transparent" /><rect x={X.f} y={n.y} width={NW} height={n.h} fill="var(--ink2)" />
          {#if n.h > 30}<text x={X.f + NW + 8} y={n.y + n.h / 2 - 3}>{n.n}</text><text class="v" x={X.f + NW + 8} y={n.y + n.h / 2 + 12}>{val(n.v)}</text>{:else}<text x={X.f + NW + 8} y={n.y + n.h / 2 + 4}>{n.n}{#if w >= 900}<tspan class="v" dx="7">{val(n.v)}</tspan>{/if}</text>{/if}
        </g>
      {/each}
      {#each Object.values(g.nk) as n (n.k)}
        <g class={['n', { on: sel === n.k, off: !touche(n.k) }]} role="button" tabindex="0" aria-pressed={sel === n.k} aria-label="{n.n}, {val(n.v)}" onclick={() => choisir(n.k)} onkeydown={(e) => clavier(e, n.k)} {@attach tip(() => ({ t: n.n, l: [CAISSES[n.k].d, val(n.v)] }))}>
          <rect x={X[n.k]} y={n.y} width={NW} height={n.h} fill={CAISSES[n.k].c} />
          <text class="k" x={X[n.k] + NW / 2} y={n.y + n.h / 2} text-anchor="middle">{n.n}</text><text class="k v" x={X[n.k] + NW / 2} y={n.y + n.h / 2 + 15} text-anchor="middle">{val(n.v)}</text>
        </g>
      {/each}
    </g>
  </svg>
</div>

<div class="petit">
  {#each [["D'où vient l'argent", Object.values(g.nr)], ["Qui l'encaisse et le dépense", Object.values(g.nk)], ['À quoi il sert', Object.values(g.nf)]] as [t, l] (t)}
    <h3>{t}</h3>
    <ul>{#each l as n (n.k)}<li><button class={{ on: sel === n.k }} aria-pressed={sel === n.k} onclick={() => choisir(n.k)}><span>{n.n}</span><b>{val(n.v)}</b><i style="width:{(100 * n.v) / Math.max(...l.map((x) => x.v))}%;background:{CAISSES[n.k]?.c ?? (n.k === 'emprunt' ? 'var(--accent)' : 'var(--bar)')}"></i></button></li>{/each}</ul>
  {/each}
</div>

<style>
  .petit { display: none; } svg { display: block; overflow: visible; }
  .l { fill: none; transition: opacity .2s; } .l:hover { opacity: .55; } .s { pointer-events: none; }
  text { font-size: 12.5px; fill: var(--ink); } .t text { font-size: 12px; fill: var(--ink2); font-weight: 600; } .v { fill: var(--ink2); font-size: 11.5px; }
  .n { cursor: pointer; } .n:hover text, .on text { text-decoration: underline; } .on text { font-weight: 700; } .off { opacity: .38; }
  .k { font-weight: 650; paint-order: stroke; stroke: var(--surface); stroke-width: 4px; stroke-linejoin: round; }
  @media (max-width: 760px) {
    .large { display: none; } .petit { display: block; }
    .petit h3 { margin: 18px 0 6px; } .petit h3:first-child { margin-top: 0; } ul { list-style: none; margin: 0; padding: 0; }
    .petit button { width: 100%; border: 0; background: none; padding: 7px 6px; display: grid; grid-template-columns: minmax(0, 1fr) auto; gap: 4px 10px; text-align: left; border-radius: 6px; font-size: .9rem; } .petit button.on { background: var(--sunk); box-shadow: inset 3px 0 var(--accent); }
    .petit i { grid-column: 1 / -1; height: 7px; border-radius: 0 4px 4px 0; min-width: 2px; }
  }
</style>
