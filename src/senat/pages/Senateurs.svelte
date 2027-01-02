<script>
  import { app, G, setQuery } from '../../lib/store.svelte.js'
  import { plain } from '../../lib/fmt.js'
  import { S, ORDRE } from '../senat.svelte.js'
  import { I, FAMS, aide } from '../indic.js'
  import Gr from '../../ui/Gr.svelte'
  import { tip } from '../../ui/tip.svelte.js'
  let q = $derived(app.route.q), vue = $derived(FAMS.includes(q.vue) ? q.vue : 'Présence'), cols = $derived(Object.keys(I).filter((k) => I[k].fam === vue)), tri = $derived(q.tri ?? 'nom'), dir = $derived(q.sens === 'asc' ? 1 : -1), limite = $state(80)
  let rows = $derived.by(() => {
    const w = plain(q.q ?? '').split(' ').filter(Boolean)
    return S.sen.filter((x) => (q.anciens === '1' || x.actif) && (!q.g || x.g === q.g) && (!q.com || x.cm === q.com) && (!q.sexe || (q.sexe === 'f') === x.f) && w.every((y) => plain(`${x.n} ${x.dep} ${x.ndep} ${x.prof}`).includes(y)))
      .sort((a, b) => (tri === 'nom' ? a.nom.localeCompare(b.nom, 'fr') * (q.sens === 'desc' ? -1 : 1) : (a[tri] == null) - (b[tri] == null) || dir * (a[tri] - b[tri])))
  })
  let ext = $derived(Object.fromEntries(cols.map((c) => { const v = S.sen.filter((x) => x.actif && x[c] != null).map((x) => x[c]).sort((a, b) => a - b); return [c, [v[0], v[Math.floor(v.length * .97)]]] })))
  const par = (c) => setQuery({ tri: c, sens: tri === c && dir === -1 ? 'asc' : 'desc' })
</script>
<div class="head"><h1>Sénateurs</h1><p class="lead">Les 348 sièges, avec tous les indicateurs triables et filtrables. L'adresse de la page garde vos filtres.</p></div>
<div class="controls">
  <input type="search" placeholder="Nom, département, métier" value={q.q ?? ''} oninput={(e) => setQuery({ q: e.target.value })} aria-label="Filtrer" />
  <select value={q.g ?? ''} onchange={(e) => setQuery({ g: e.target.value })} aria-label="Groupe"><option value="">Tous les groupes</option>{#each ORDRE as g}<option value={g}>{G[g].n}</option>{/each}</select>
  <select value={q.com ?? ''} onchange={(e) => setQuery({ com: e.target.value })} aria-label="Commission"><option value="">Toutes les commissions</option>{#each Object.entries(S.meta.commissions) as [c, n]}<option value={c}>{n}</option>{/each}</select>
  <select value={q.sexe ?? ''} onchange={(e) => setQuery({ sexe: e.target.value })} aria-label="Femmes et hommes"><option value="">Femmes et hommes</option><option value="f">Femmes</option><option value="h">Hommes</option></select>
  <label><input type="checkbox" checked={q.anciens === '1'} onchange={(e) => setQuery({ anciens: e.target.checked ? '1' : '' })} /> Inclure ceux qui ne siègent plus</label></div>
<div class="controls"><div class="seg">{#each FAMS as f}<button class={{ on: vue === f }} onclick={() => setQuery({ vue: f, tri: '', sens: '' })}>{f}</button>{/each}</div><span class="nb">{rows.length} sénateurs</span></div>
<div class="panel flat"><div class="scroll"><table>
  <thead><tr><th><button onclick={() => setQuery({ tri: 'nom', sens: tri === 'nom' && q.sens !== 'desc' ? 'desc' : 'asc' })}>Nom</button></th><th>Groupe</th><th>Département</th>{#each cols as c}<th class="r" aria-sort={tri === c ? (dir === -1 ? 'descending' : 'ascending') : undefined}><button class={{ act: tri === c }} onclick={() => par(c)} {@attach tip(aide(c))}>{I[c].s}{tri === c ? (dir === -1 ? ' ↓' : ' ↑') : ''}</button></th>{/each}</tr></thead>
  <tbody>{#each rows.slice(0, limite) as x (x.id)}<tr><td class="nm"><a href="#/senat/senateur/{x.id}">{x.n}</a></td><td><Gr g={x.g} /></td><td class="mut">{x.dep}</td>
    {#each cols as c}{@const z = x[c] == null ? 0 : Math.max(0, Math.min(1, (x[c] - ext[c][0]) / (ext[c][1] - ext[c][0] || 1)))}<td class="r c"><i style="width:{z * 88}%"></i><span class={{ mut: x[c] == null }}>{I[c].f(x[c])}</span></td>{/each}</tr>{/each}</tbody></table></div>
  {#if rows.length > limite}<button class="more" onclick={() => (limite += 300)}>Afficher la suite ({rows.length - limite} restants)</button>{/if}</div>
<style>
  .nb { color: var(--page-ink2); font-size: .87rem; } thead th { background: var(--sunk); padding: 9px; min-width: 88px; } th button { border: 0; background: none; font: inherit; padding: 0; text-align: inherit; } th button.act { color: var(--accent); }
  tbody tr:hover { background: var(--sunk); } .nm { white-space: nowrap; font-weight: 550; } .nm a { text-decoration: none; } .nm a:hover { text-decoration: underline; } .c { position: relative; white-space: nowrap; } .c i { position: absolute; right: 6px; bottom: 3px; height: 3px; background: var(--bar); opacity: .42; border-radius: 2px; } .more { width: 100%; padding: 12px; border: 0; background: var(--sunk); }
</style>
