<script>
  import { app, G, setQuery } from '../../lib/store.svelte.js'
  import { carte, classes, dominant, moyenne } from '../../lib/geo.js'
  import { S, ORDRE, zone, nomZone } from '../senat.svelte.js'
  import { I, FAMS, vivier, classer, mediane, aide } from '../indic.js'
  import France from '../../ui/France.svelte'
  import Gr from '../../ui/Gr.svelte'
  import Info from '../../ui/Info.svelte'
  import Sen from '../Sen.svelte'
  let geo = $state.raw(null), err = $state(false); carte().then((c) => (geo = c)).catch(() => (err = true))
  let q = $derived(app.route.q), arg = $derived(app.route.parts[2]), k = $derived(I[arg] ? arg : null), ecart = $derived(q.e === '1' && !!k), sel = $derived(q.z ?? null)
  let val = $derived.by(() => {
    if (!k) return new Map()
    const l = classer(vivier(), k), med = {}
    if (!ecart) return new Map(l.map((r) => [r.id, r.v]))
    for (const g of ORDRE) med[g] = mediane(l.filter((r) => r.x.g === g).map((r) => r.v))
    return new Map(l.filter((r) => r.x.g !== 'NI').map((r) => [r.id, r.v - med[r.x.g]]))
  })
  let z = $derived.by(() => {
    const m = {}
    for (const x of S.sen) if (x.actif) (m[zone(x)] ??= { id: zone(x), nom: nomZone(x), s: [] }).s.push(x)
    return Object.values(m).map((o) => { const v = o.s.map((x) => val.get(x.id)).filter((y) => y != null); return { ...o, n: v.length, v: moyenne(v) } }).sort((a, b) => (b.v ?? -1e9) - (a.v ?? -1e9) || a.nom.localeCompare(b.nom, 'fr'))
  })
  let par = $derived(Object.fromEntries(z.map((o) => [o.id, o]))), cl = $derived(classes(z.map((o) => o.v), ecart)), cur = $derived(sel ? par[sel] : null)
  const f = $derived((v) => (v == null ? 'n.d.' : ecart ? (v > 0 ? '+' : v < 0 ? '−' : '') + I[k].f(Math.abs(v)).replace('%', 'pts') : I[k].f(v)))
  const compte = (s) => ORDRE.map((g) => [g, s.filter((x) => x.g === g).length]).filter((x) => x[1]).sort((a, b) => b[1] - a[1])
  const fond = $derived((id) => { const o = par[id]; if (!o) return null; if (!k) { const g = dominant(o.s); return g ? G[g].c : '#a9b2c1' } return cl.couleurs[cl.de(o.v)] ?? null })
  const bulle = $derived((id) => { const o = par[id]; if (!o) return { t: 'Aucun sénateur', l: [] }; return { t: o.nom, l: k ? [o.v == null ? 'Aucun sénateur comparable : mandats trop récents ou présidences.' : `${I[k].s} : ${f(o.v)}, moyenne de ${o.n} sur ${o.s.length}`] : compte(o.s).map(([g, n]) => `${G[g].n} : ${n}`) } })
  const aller = (x) => { const p = new URLSearchParams(q).toString(); location.hash = `/senat/cartes/${x}${p ? '?' + p : ''}` }
  const choisir = (id) => setQuery({ z: id === sel ? '' : id })
  const EC = { t: 'Écart au groupe', l: ['Différence entre un sénateur et la médiane de son groupe, puis moyenne par département. Zéro : comme ses collègues.'], w: 'Les groupes ne sont pas élus aux mêmes endroits. Sans cette correction, une carte montre souvent où sont élus les groupes.' }
</script>
<div class="head"><h1>Cartes du Sénat</h1><p class="lead">Les sénateurs sont élus par département. Choisissez un indicateur, puis touchez un département pour voir les siens.</p></div>
<div class="controls">
  <label>Indicateur <select value={k ?? 'groupe'} onchange={(e) => aller(e.target.value)}><option value="groupe">Groupe politique</option>{#each FAMS as fam}<optgroup label={fam}>{#each Object.keys(I).filter((x) => I[x].fam === fam) as x}<option value={x}>{I[x].s}</option>{/each}</optgroup>{/each}</select></label>{#if k}<Info c={aide(k)} />
  <div class="seg" role="group" aria-label="Valeur affichée"><button class={{ on: !ecart }} aria-pressed={!ecart} onclick={() => setQuery({ e: '' })}>Valeur</button><button class={{ on: ecart }} aria-pressed={ecart} onclick={() => setQuery({ e: '1' })}>Écart au groupe</button></div><Info c={EC} />{/if}
  <label>Département <select value={sel ?? ''} onchange={(e) => setQuery({ z: e.target.value })}><option value="">Choisir</option>{#each z.toSorted((a, b) => a.nom.localeCompare(b.nom, 'fr')) as o}<option value={o.id}>{o.nom}</option>{/each}</select></label></div>
{#if err}<p class="panel">La carte n'a pas pu être chargée. Vérifiez la connexion puis rechargez.</p>{:else if geo}
<div class="grid side">
  <div class="panel"><header><h2>{k ? I[k].s : 'Groupe politique'}</h2><p>{k ? (ecart ? EC.l[0] : `${I[k].d} Moyenne des sénateurs de chaque département.`) : 'Groupe qui a le plus de sénateurs dans chaque département. Gris : égalité.'}</p></header><div class="fr"><France {geo} {fond} aide={bulle} {choisir} {sel} label="{k ? I[k].s : 'Groupe politique'} par département" /></div></div>
  <div class="grid" style="align-content:start">
    <div class="panel"><h3 style="margin-bottom:8px">Légende</h3>{#if k}<ul class="leg">{#each cl.bornes as b}<li><i style="background:{b.c}"></i>{f(b.a)}{b.a === b.b ? '' : ` à ${f(b.b)}`} <span class="mut">{b.n} départements</span></li>{/each}</ul>{:else}<p class="lg">{#each ORDRE as g}<Gr {g} />{/each}</p>{/if}</div>
    {#if cur}<div class="panel"><header><h3>{cur.nom}</h3>{#if k}<p>{cur.v == null ? 'Aucun sénateur comparable' : f(cur.v)}</p>{/if}</header><ul class="list">{#each cur.s as x (x.id)}<li class="row"><Sen id={x.id} /><span class="num">{k ? I[k].f(x[k]) : ''}</span></li>{/each}</ul></div>{/if}
    {#if k}<div class="panel"><header><h3>Aux deux bouts</h3></header><ol class="bt">{#each z.filter((o) => o.v != null).slice(0, 5) as o}<li class="row"><button onclick={() => choisir(o.id)}>{o.nom}</button><span class="num">{f(o.v)}</span></li>{/each}<li class="mut">…</li>{#each z.filter((o) => o.v != null).slice(-5) as o}<li class="row"><button onclick={() => choisir(o.id)}>{o.nom}</button><span class="num">{f(o.v)}</span></li>{/each}</ol><p class="note">Un à douze sénateurs par département : un seul élu peut faire basculer la moyenne.</p></div>{/if}</div>
</div>
{/if}
<style>.fr { max-width: 640px; margin: 0 auto; } .leg, .bt { list-style: none; margin: 0; padding: 0; display: grid; gap: 6px; font-size: .88rem; } .leg li { display: flex; align-items: center; gap: 8px; } .leg i { width: 18px; height: 12px; border-radius: 2px; } .leg .mut { margin-left: auto; } .lg { display: flex; flex-wrap: wrap; gap: 6px 14px; } .bt { margin-bottom: 10px; } .bt button { border: 0; background: none; padding: 0; text-decoration: underline; text-decoration-color: var(--line); text-underline-offset: 3px; text-align: left; }</style>
