<script>
  import { app, G, ORDER, load, setQuery } from '../lib/store.svelte.js'
  import { plain } from '../lib/fmt.js'
  import { A } from '../lib/aide.js'
  import { K, FAMS, SENS, bouts, classer, classerG, vivier, def, aideRang, fmtG } from '../lib/classements.js'
  import { tip } from '../ui/tip.svelte.js'
  import Info from '../ui/Info.svelte'
  import Dep from '../ui/Dep.svelte'
  import Gr from '../ui/Gr.svelte'
  import Sens from '../ui/Sens.svelte'
  import Carte from '../ui/Carte.svelte'
  let gr = $state(null); load('groupes').then((x) => (gr = x))
  let q = $derived(app.route.q), k = $derived(K[app.route.parts[1]] ? app.route.parts[1] : null)
  let grp = $derived(q.vue === 'groupes' || !!K[k]?.groupe), role = $derived(q.role === '1'), g = $derived(q.g ?? ''), pool = $derived(vivier({ g, role }))
  let fam = $derived(q.cat === 'tout' || FAMS.includes(q.cat) ? q.cat : ''), envers = $derived(q.ordre === 'pire')
  let keys = $derived(Object.keys(K).filter((x) => (grp || !K[x].groupe) && (fam === 'tout' ? true : fam ? K[x].fam === fam : K[x].star)))
  // Positifs et négatifs d'abord, neutres ensuite ; les plus parlants en tête.
  const tri = (l) => l.toSorted((a, b) => (K[b].star ?? 0) - (K[a].star ?? 0) || K[b].pol - K[a].pol)
  let lots = $derived([['Bons et mauvais points', 'Ces indicateurs ont un sens de lecture : on peut parler de meilleurs et de pires.', tri(keys.filter((x) => K[x].pol))], ['Statistiques neutres', 'Le plus et le moins, sans jugement : aucun des deux bouts n’est meilleur.', tri(keys.filter((x) => !K[x].pol))]].filter((l) => l[2].length))
  const onglets = [['', 'L’essentiel'], ...FAMS.map((f) => [f, f]), ['tout', 'Tout']]
  const essentiel = { t: 'L’essentiel', l: ['Les indicateurs les plus parlants de chaque catégorie.'], w: 'Pour se faire une idée en une minute, avant de creuser.' }

  // Page d'un classement
  let cl = $derived(!k ? [] : grp ? (gr ? classerG(gr, k) : []) : classer(pool, k)), b = $derived(k && bouts(k)), m = $derived(k && def(k)), f = $derived(k && (grp ? fmtG(k) : m.f))
  let cherche = $state(''), max = $derived(Math.max(...cl.map((r) => r.v), 1e-9))
  let rows = $derived((envers ? cl.toReversed() : cl).filter((r) => grp || !cherche || plain(r.x.n + ' ' + r.x.dep).includes(plain(cherche))))
</script>
<div class="head">
  <h1>{k ? m.s : 'Palmarès'}</h1>
  <p class="lead">{k ? m.d : 'Les meilleurs, les pires et les extrêmes, par député ou par groupe. Chaque carte indique le sens de lecture : une valeur élevée peut être un bon point, un mauvais point, ou ni l’un ni l’autre.'}</p>
</div>
<div class="controls">
  {#if k}<a class="btn" href="#/palmares{grp ? '?vue=groupes' : ''}">Tous les classements</a>{/if}
  {#if !K[k]?.groupe}<div class="seg" role="group" aria-label="Qui classer"><button class={{ on: !grp }} aria-pressed={!grp} onclick={() => setQuery({ vue: '' })}>Députés</button><button class={{ on: grp }} aria-pressed={grp} onclick={() => setQuery({ vue: 'groupes' })}>Groupes</button></div>{/if}
  {#if k}<div class="seg" role="group" aria-label="Ordre"><button class={{ on: !envers }} aria-pressed={!envers} onclick={() => setQuery({ ordre: '' })}>{K[k].pol ? 'Meilleurs d’abord' : 'Du plus au moins'}</button><button class={{ on: envers }} aria-pressed={envers} onclick={() => setQuery({ ordre: 'pire' })}>{K[k].pol ? 'Pires d’abord' : 'Du moins au plus'}</button></div>{/if}
  {#if !grp}
    <label>Groupe <select value={g} onchange={(e) => setQuery({ g: e.target.value })}><option value="">Tous</option>{#each ORDER as x}<option value={x}>{G[x].n}</option>{/each}</select></label>
    <label><input type="checkbox" checked={role} onchange={(e) => setQuery({ role: e.target.checked ? '1' : '' })} /> Inclure les présidents (Assemblée, groupe, commission) et ex-ministres</label>
  {/if}
</div>
{#if k}
  <div class="grid side">
    <div class="panel">
      {#if !grp}<div class="controls"><input type="search" bind:value={cherche} placeholder="Trouver un député ou un département" aria-label="Trouver un député ou un département" /><span class="mut">{rows.length === cl.length ? `${cl.length} classés` : `${rows.length} sur ${cl.length} classés`}</span></div>{/if}
      <table><thead><tr><th class="r">Rang</th><th>{grp ? 'Groupe' : 'Député'}</th>{#if !grp}<th class="ci">Circonscription</th>{/if}<th class="va">{m.s}</th></tr></thead><tbody>
        {#each rows as r (r.id)}<tr><td class="r mut">{r.rg}</td><td>{#if grp}<Gr g={r.g} link /> <span class="mut ci">{G[r.g].n}</span>{:else}<Dep id={r.id} photo />{/if}</td>{#if !grp}<td class="mut ci">{r.x.dep}{r.x.role ? `, ${r.x.role.toLowerCase()}` : ''}</td>{/if}<td class="va"><span class="num">{f(r.v)}</span><i style="width:{Math.max(0, (100 * r.v) / max)}%;background:{grp ? r.c : 'var(--bar)'}"></i></td></tr>{:else}<tr><td colspan="4" class="mut">Aucun résultat. Effacez la recherche ou changez de groupe.</td></tr>{/each}
      </tbody></table>
    </div>
    <aside class="panel lire"><h2>Comment lire</h2><Sens {k} /><p>{SENS[K[k].pol].d}</p>
      <p><b class={b.debut.c}>Rang 1 : {K[k].pol ? 'le meilleur' : 'la valeur la plus haute'}.</b> {b.debut.t} : {b.debut.d}.</p>
      <p><b class={b.fin.c}>Dernier rang : {K[k].pol ? 'le pire' : 'la valeur la plus basse'}.</b> {b.fin.t} : {b.fin.d}.</p>
      <h3>Pourquoi c'est utile</h3><p>{m.w}</p>
      <p class="note">{grp ? `Valeur d’un groupe : ${K[k].gu ?? 'moyenne par député'}. Les non-inscrits ne forment pas un groupe et ne sont pas classés.` : 'À valeur égale, même rang. Députés en exercice ayant siégé pour au moins 1 000 scrutins. Les congés maladie et maternité ne sont pas publiés.'}</p>
    </aside>
  </div>
{:else}
  <div class="cats" role="group" aria-label="Catégorie">{#each onglets as [v, l]}<button class={{ on: fam === v }} aria-pressed={fam === v} onclick={() => setQuery({ cat: v })} {@attach tip(A[v] ?? (v ? null : essentiel))}>{l}</button>{/each}</div>
  {#each lots as [t, d, l] (t)}
    <section class="sect lot"><h2>{t}</h2><p>{d}</p>
      <div class="cartes">{#each l as x (x)}{#if !grp || gr}<Carte k={x} {pool} gr={grp ? gr : null} />{/if}{/each}</div></section>
  {/each}
  <p class="lead fin">{grp ? 'Les non-inscrits ne forment pas un groupe et ne sont pas classés.' : 'Députés en exercice ayant siégé pour au moins 1 000 scrutins.'} Les congés maladie et maternité ne figurent pas dans les données ouvertes : un mauvais rang peut avoir une excellente raison. <a href="#/methode">Méthode</a></p>
{/if}
<style>
  .cats { display: flex; flex-wrap: wrap; gap: 2px 20px; border-bottom: 1px solid var(--page-line); margin-top: 22px; } .cats button { border: 0; background: none; padding: 9px 0; color: var(--page-ink2); font-size: 1.02rem; } .cats button:hover { color: var(--page-ink); } .cats .on { color: var(--page-ink); font-weight: 650; box-shadow: inset 0 -3px var(--page-link); }
  .lot { margin-top: 26px; } .fin { font-size: .9rem; margin-top: 22px; }
  .va { width: 34%; } .va .num { display: block; } .va i { display: block; height: 3px; border-radius: 0 2px 2px 0; margin-top: 3px; min-width: 1px; }
  .lire { align-self: start; display: grid; gap: 11px; justify-items: start; font-size: .92rem; position: sticky; top: 70px; } .pos { color: var(--pour); } .neg { color: var(--contre); }
  @media (max-width: 960px) { .lire { order: -1; position: static; } } @media (max-width: 640px) { .ci { display: none; } }
</style>
