<script>
  import { app, setQuery, G } from '../../lib/store.svelte.js'
  import { plain } from '../../lib/fmt.js'
  import { ORDRE } from '../senat.svelte.js'
  import { I, FAMS, vivier, classer, aideRang, bouts } from '../indic.js'
  import { tip } from '../../ui/tip.svelte.js'
  import Info from '../../ui/Info.svelte'
  import Rang from '../Rang.svelte'
  import Sen from '../Sen.svelte'
  let q = $derived(app.route.q), k = $derived(I[app.route.parts[2]] ? app.route.parts[2] : null), pool = $derived(vivier({ g: q.g ?? '', role: q.role === '1' }))
  let cl = $derived(k ? classer(pool, k) : []), pire = $derived(q.ordre === 'pire'), b = $derived(k ? bouts(k) : null), cherche = $state('')
  let l = $derived((pire ? cl.toReversed() : cl).filter((r) => !cherche || plain(`${r.x.n} ${r.x.dep}`).includes(plain(cherche)))), top = $derived(Math.max(...cl.map((r) => r.v), 1e-9))
  const qs = $derived((o) => { const p = new URLSearchParams(q).toString(); return o + (p ? '?' + p : '') })
</script>
{#snippet filtres()}
  <select value={q.g ?? ''} onchange={(e) => setQuery({ g: e.target.value })} aria-label="Groupe"><option value="">Tous les groupes</option>{#each ORDRE as g}<option value={g}>{G[g].n}</option>{/each}</select>
  <label><input type="checkbox" checked={q.role === '1'} onchange={(e) => setQuery({ role: e.target.checked ? '1' : '' })} /> Inclure les présidents et ex-ministres</label>
{/snippet}
{#if !k}
  <div class="head"><h1>Palmarès des sénateurs</h1><p class="lead">{pool.length} sénateurs comparés, avec au moins un an de mandat depuis octobre 2023. Chaque carte dit si une valeur élevée est bonne, mauvaise ou neutre.</p></div>
  <div class="controls">{@render filtres()}</div>
  {#each FAMS as f}<section class="sect"><h2 style="margin-bottom:12px">{f}</h2><div class="cq"><div class="cartes">{#each Object.keys(I).filter((x) => I[x].fam === f) as x (x)}<Rang k={x} {pool} />{/each}</div></div></section>{/each}
{:else}
  <div class="head"><p><a href={qs('#/senat/palmares')}>Tous les classements</a></p><h1>{I[k].s} <Info c={aideRang(k)} /></h1><p class="lead">{I[k].d} {I[k].w}</p></div>
  <div class="controls">
    <select value={k} onchange={(e) => (location.hash = qs(`#/senat/palmares/${e.target.value}`))} aria-label="Indicateur">{#each FAMS as f}<optgroup label={f}>{#each Object.keys(I).filter((x) => I[x].fam === f) as x}<option value={x}>{I[x].s}</option>{/each}</optgroup>{/each}</select>
    <div class="seg">{#each [['', b.haut], ['pire', b.bas]] as [v, z]}<button class={{ on: pire === (v === 'pire') }} onclick={() => setQuery({ ordre: v })} {@attach tip({ t: z.t, l: [z.d] })}>{z.n}</button>{/each}</div>
    {@render filtres()}<input type="search" placeholder="Nom ou département" bind:value={cherche} aria-label="Filtrer" /><a class="btn" href="#/senat/cartes/{k}">Voir la carte</a></div>
  <div class="panel flat"><div class="scroll"><table><thead><tr><th class="r">Rang</th><th>Sénateur</th><th>Département</th><th style="width:36%">{I[k].s}</th></tr></thead>
    <tbody>{#each l as r (r.id)}<tr><td class="r num">{r.rg}</td><td><Sen id={r.id} /></td><td class="mut">{r.x.dep}</td><td><div class="b"><i style="width:calc((100% - 74px) * {r.v / top})"></i>{I[k].f(r.v)}</div></td></tr>{/each}</tbody></table></div></div>
{/if}
<style>.b { display: flex; align-items: center; gap: 7px; white-space: nowrap; min-width: 130px; } .b i { height: 11px; min-width: 2px; background: var(--bar); border-radius: 0 4px 4px 0; } thead th { background: var(--sunk); padding: 9px; }</style>
