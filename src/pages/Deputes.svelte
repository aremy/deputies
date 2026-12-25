<script>
  import { A } from '../lib/aide.js'
  import { app, G, ORDER, setQuery } from '../lib/store.svelte.js'
  import { plain, pc } from '../lib/fmt.js'
  import { M, aide, label } from '../lib/metrics.js'
  import Gr from '../ui/Gr.svelte'
  import { tip } from '../ui/tip.svelte.js'
  import Info from '../ui/Info.svelte'
  const sets = { Présence: ['part', 'sol', 'jours', 'com', 'deleg', 'absown', 'nonsout'], Votes: ['part', 'loy', 'ndiss', 'abst', 'gagne', 'fix', 'contra'], Parole: ['mots', 'min', 'inter', 'subies', 'appl', 'rires', 'host', 'court', 'alarm'], Production: ['amd', 'amdok', 'amdtx', 'cosign', 'qe', 'qag', 'ppl'], Profil: ['age', 'anc', 'legs', 'parts', 'rev'] }
  let q = $derived(app.route.q), set = $derived(sets[q.vue] ? q.vue : 'Présence'), cols = $derived(sets[set])
  let sort = $derived(q.tri ?? 'nom'), dir = $derived(q.sens === 'asc' ? 1 : -1), limit = $state(80), graph = $derived(q.graphe === '1')
  let gx = $derived(M[q.x] ? q.x : 'part'), gy = $derived(M[q.y] ? q.y : 'mots')
  let regions = [...new Set(app.deps.map((x) => x.region))].filter(Boolean).sort()
  let rows = $derived.by(() => {
    const w = plain(q.q ?? '').split(' ').filter(Boolean)
    return app.deps.filter((x) => (q.anciens === '1' || x.actif) && (!q.g || x.g === q.g) && (!q.sexe || x.civ === q.sexe) && (!q.region || x.region === q.region) && w.every((y) => plain(`${x.n} ${x.dep} ${x.ndep} ${x.prof ?? ''}`).includes(y)))
      .sort((a, b) => sort === 'nom' ? a.nom.localeCompare(b.nom, 'fr') * (q.sens === 'desc' ? -1 : 1) : (a[sort] == null) - (b[sort] == null) || dir * (a[sort] - b[sort]))
  })
  let ext = $derived(Object.fromEntries(cols.map((c) => { const v = app.deps.filter((x) => x.actif && x[c] != null).map((x) => x[c]).sort((a, b) => a - b); return [c, [v[0], v[Math.floor(v.length * .97)]]] })))
  const by = (c) => setQuery({ tri: c, sens: sort === c && dir === -1 ? 'asc' : 'desc' })
  let w = $state(900); const H = 520
  let pts = $derived.by(() => {
    if (!graph) return null
    const d = rows.filter((x) => x[gx] != null && x[gy] != null && x.nb >= 300), qx = d.map((x) => x[gx]).sort((a, b) => a - b), qy = d.map((x) => x[gy]).sort((a, b) => a - b)
    if (!d.length) return null
    const X0 = qx[0], X1 = qx.at(-1), Y0 = qy[0], Y1 = qy.at(-1), sx = (v) => 52 + (w - 72) * (v - X0) / (X1 - X0 || 1), sy = (v) => H - 38 - (H - 60) * Math.sqrt((v - Y0) / (Y1 - Y0 || 1))
    const p = d.map((x) => ({ x, cx: sx(x[gx]), cy: sy(x[gy]) })), lab = [...p].sort((a, b) => Math.abs(b.cx - w / 2) / w + (H - b.cy) / H - Math.abs(a.cx - w / 2) / w - (H - a.cy) / H), kept = []
    for (const l of lab) { if (kept.length > 13) break; if (kept.every((k) => Math.abs(k.cy - l.cy) > 14 || Math.abs(k.cx - l.cx) > 120)) kept.push(l) }
    return { p, kept, mx: sx(qx[qx.length >> 1]), my: sy(qy[qy.length >> 1]), X0, X1, Y0, Y1, mdx: qx[qx.length >> 1], mdy: qy[qy.length >> 1] }
  })
</script>
<div class="head"><h1>{app.roast ? 'Le trombinoscope des suspects' : 'Députés'}</h1><p class="lead">{app.roast ? 'Triez par ce que vous voulez leur reprocher.' : 'Tous les indicateurs individuels, triables et filtrables. L’adresse de la page garde vos filtres.'}</p></div>
<div class="controls">
  <input type="search" placeholder="Nom, département, métier" value={q.q ?? ''} oninput={(e) => setQuery({ q: e.target.value })} aria-label="Filtrer" />
  <select value={q.g ?? ''} onchange={(e) => setQuery({ g: e.target.value })} aria-label="Groupe"><option value="">Tous les groupes</option>{#each ORDER as g}<option value={g}>{G[g].n}</option>{/each}</select>
  <select value={q.region ?? ''} onchange={(e) => setQuery({ region: e.target.value })} aria-label="Région"><option value="">Toutes les régions</option>{#each regions as r}<option>{r}</option>{/each}</select>
  <select value={q.sexe ?? ''} onchange={(e) => setQuery({ sexe: e.target.value })} aria-label="Femmes et hommes"><option value="">Femmes et hommes</option><option value="Mme">Femmes</option><option value="M.">Hommes</option></select>
  <label><input type="checkbox" checked={q.anciens === '1'} onchange={(e) => setQuery({ anciens: e.target.checked ? '1' : '' })} /> Inclure ceux qui ne siègent plus</label>
  <div class="seg" style="margin-left:auto"><button class={{ on: !graph }} onclick={() => setQuery({ graphe: '' })}>Tableau</button><button class={{ on: graph }} onclick={() => setQuery({ graphe: '1' })}>Nuage</button></div>
</div>
{#if graph}
  <div class="controls">
    <label>Horizontal <select value={gx} onchange={(e) => setQuery({ x: e.target.value })}>{#each Object.keys(M) as k}<option value={k}>{label(k, app.roast)}</option>{/each}</select></label><Info k={gx} />
    <label>Vertical <select value={gy} onchange={(e) => setQuery({ y: e.target.value })}>{#each Object.keys(M) as k}<option value={k}>{label(k, app.roast)}</option>{/each}</select></label><Info k={gy} />
  </div>
  <div class="panel" bind:clientWidth={w}>
    {#if pts}<svg width={w - 44} height={H} viewBox="0 0 {w} {H}" role="img" aria-label="{M[gx].s} et {M[gy].s}">
      <line x1={pts.mx} x2={pts.mx} y1="14" y2={H - 38} class="med" /><line x1="52" x2={w - 20} y1={pts.my} y2={pts.my} class="med" />
      <text x={pts.mx + 5} y="22">Médiane {M[gx].f(pts.mdx)}</text><text x={w - 20} y={pts.my - 6} text-anchor="end">Médiane {M[gy].f(pts.mdy)}</text>
      {#each pts.p as p (p.x.id)}<a href="#/depute/{p.x.id}" tabindex="-1" aria-label={p.x.n}><circle cx={p.cx} cy={p.cy} r="4.6" fill={G[p.x.g].c} {@attach tip(() => ({ t: `${p.x.n} (${p.x.g})`, l: [`${M[gx].s} : ${M[gx].f(p.x[gx])}`, `${M[gy].s} : ${M[gy].f(p.x[gy])}`] }))} /></a>{/each}
      {#each pts.kept as l}<text class="nm" x={l.cx + (l.cx > w - 130 ? -8 : 8)} y={l.cy + 4} text-anchor={l.cx > w - 130 ? 'end' : 'start'}>{l.x.nom} ({l.x.g})</text>{/each}
      <text x={w / 2} y={H - 8} text-anchor="middle" class="ax">{M[gx].s}, de {M[gx].f(pts.X0)} à {M[gx].f(pts.X1)}</text><text transform="translate(16 {H / 2}) rotate(-90)" text-anchor="middle" class="ax">{M[gy].s}, jusqu'à {M[gy].f(pts.Y1)}</text>
    </svg>{/if}
    <p class="note">Un point par député ayant siégé pour au moins 300 scrutins. L'échelle verticale est compressée (racine carrée) pour séparer les petites valeurs.</p>
  </div>
{:else}
  <div class="controls"><div class="seg">{#each Object.keys(sets) as s}<button class={{ on: set === s }} onclick={() => setQuery({ vue: s, tri: '', sens: '' })} {@attach tip(A[s])}>{s}</button>{/each}</div><span style="color:var(--page-ink2);font-size:.87rem">{rows.length} députés</span></div>
  <div class="panel flat"><div class="scroll"><table>
    <thead><tr><th><button onclick={() => setQuery({ tri: 'nom', sens: sort === 'nom' && q.sens !== 'desc' ? 'desc' : 'asc' })}>Nom</button></th><th>Groupe</th><th>Circonscription</th>{#each cols as c}<th class="r" aria-sort={sort === c ? (dir === -1 ? 'descending' : 'ascending') : undefined}><button class={{ act: sort === c }} onclick={() => by(c)} {@attach tip(aide(c))}>{label(c, app.roast)}{sort === c ? (dir === -1 ? ' ↓' : ' ↑') : ''}</button></th>{/each}</tr></thead>
    <tbody>{#each rows.slice(0, limit) as x (x.id)}<tr><td class="nm"><a href="#/depute/{x.id}">{x.n}</a></td><td><Gr g={x.g} /></td><td class="mut">{x.dep} {x.circo}</td>
      {#each cols as c}{const z = $derived(x[c] == null ? 0 : Math.max(0, Math.min(1, (x[c] - ext[c][0]) / (ext[c][1] - ext[c][0] || 1))))}<td class="r c"><i style="width:{z * 88}%"></i><span class={{ mut: x[c] == null }}>{M[c].f(x[c])}</span></td>{/each}</tr>{/each}</tbody>
  </table></div>
  {#if rows.length > limit}<button class="more" onclick={() => (limit += 200)}>Afficher la suite ({rows.length - limit} restants)</button>{/if}</div>
{/if}
<style>
  thead th { position: sticky; top: 0; background: var(--sunk); padding: 9px; min-width: 88px; } th button { border: 0; background: none; font: inherit; padding: 0; text-align: inherit; } th button.act { color: var(--accent); }
  tbody tr:hover { background: var(--sunk); } .nm { white-space: nowrap; font-weight: 550; } .nm a { text-decoration: none; } .nm a:hover { text-decoration: underline; }
  .c { position: relative; white-space: nowrap; } .c i { position: absolute; right: 6px; bottom: 3px; height: 3px; background: var(--bar); opacity: .42; border-radius: 2px; } .more { width: 100%; padding: 12px; border: 0; background: var(--sunk); }
  svg { display: block; max-width: 100%; height: auto; } circle { stroke: var(--surface); stroke-width: 1.5; } a:hover circle { stroke: var(--ink); } .med { stroke: var(--ink2); stroke-dasharray: 6 4; opacity: .6; } text { font-size: 11px; fill: var(--ink2); } .ax { font-weight: 600; } text.nm { fill: var(--ink); font-weight: 550; pointer-events: none; paint-order: stroke; stroke: var(--surface); stroke-width: 3px; }
</style>
