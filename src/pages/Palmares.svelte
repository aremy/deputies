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
  let envers = $derived(q.ordre === 'pire')
  // Une seule page : chaque famille, avec ses indicateurs à deux sens, puis les comportements, puis les neutres.
  const LOTS = [['Meilleurs et pires', 'plus la valeur est élevée, mieux c’est.', ['deux']], ['Comportements à remarquer', 'seuls les plus concernés sont cités, en bien ou en mal.', ['neg', 'pos']], ['Statistiques neutres', 'le plus et le moins, sans jugement.', ['neu']]]
  const INTRO = {
    Présence: ['Qui vient voter, qui siège en commission.', 'semaine'], Votes: ['Fidélité au groupe, contradictions, abstentions.', 'votes'], Parole: ['Qui parle, sur quel ton, avec quelles réactions.', 'seance'],
    Production: ['Amendements, questions et propositions de loi.', 'amendements'], Profil: ['Âge, expérience et intérêts déclarés à la HATVP.', 'limites'],
  }
  let plan = $derived(FAMS.map((f) => [f, LOTS.map(([t, d, ty]) => [t, d, Object.keys(K).filter((x) => K[x].fam === f && ty.includes(K[x].ty) && (grp || !K[x].groupe)).sort((a, b) => (K[b].star ?? 0) - (K[a].star ?? 0) || K[a].ty.localeCompare(K[b].ty))]).filter((l) => l[2].length)]))
  let actif = $state(FAMS[0])
  const calme = matchMedia('(prefers-reduced-motion: reduce)').matches
  const aller = (id, doux = true) => document.getElementById(id)?.scrollIntoView({ behavior: doux && !calme ? 'smooth' : 'auto', block: 'start' })
  let som = $state(null)
  $effect(() => { const f = actif, n = som?.children[FAMS.indexOf(f)]; if (n) som.scrollTo({ top: n.offsetTop + n.offsetHeight - som.clientHeight, left: n.offsetLeft - 20, behavior: calme ? 'auto' : 'smooth' }) })
  // Le sommaire suit la lecture ; ?cat=Votes ouvre la page à la bonne hauteur.
  const suivre = (f) => (node) => {
    const o = new IntersectionObserver((e) => e[0].isIntersecting && (actif = f), { rootMargin: '-130px 0px -65% 0px' })
    o.observe(node); if (app.route.q.cat === f) requestAnimationFrame(() => aller('f-' + f, false))
    return () => o.disconnect()
  }

  // Page d'un classement
  let cl = $derived(!k ? [] : grp ? (gr ? classerG(gr, k) : []) : classer(pool, k)), b = $derived(k && bouts(k)), deux = $derived(K[k]?.ty === 'deux'), m = $derived(k && def(k)), f = $derived(k && (grp ? fmtG(k) : m.f))
  let cherche = $state(''), max = $derived(Math.max(...cl.map((r) => r.v), 1e-9))
  let rows = $derived((envers ? cl.toReversed() : cl).filter((r) => grp || !cherche || plain(r.x.n + ' ' + r.x.dep).includes(plain(cherche))))
</script>
<div class="head">
  <h1>{k ? m.s : 'Palmarès'}</h1>
  <p class="lead">{k ? m.d : 'Les classements, par député ou par groupe. Chaque carte dit comment la lire : meilleurs et pires, comportement à remarquer, ou simple statistique neutre.'}</p>
</div>
<div class="controls">
  {#if k}<a class="btn" href="#/palmares{grp ? '?vue=groupes' : ''}">Tous les classements</a>{#if !grp}<a class="btn" href="#/cartes/{k}">Voir sur la carte</a>{/if}{/if}
  {#if !K[k]?.groupe}<div class="seg" role="group" aria-label="Qui classer"><button class={{ on: !grp }} aria-pressed={!grp} onclick={() => setQuery({ vue: '' })}>Députés</button><button class={{ on: grp }} aria-pressed={grp} onclick={() => setQuery({ vue: 'groupes' })}>Groupes</button></div>{/if}
  {#if k}<div class="seg" role="group" aria-label="Ordre"><button class={{ on: !envers }} aria-pressed={!envers} onclick={() => setQuery({ ordre: '' })}>{deux ? 'Meilleurs d’abord' : 'Du plus au moins'}</button><button class={{ on: envers }} aria-pressed={envers} onclick={() => setQuery({ ordre: 'pire' })}>{deux ? 'Pires d’abord' : 'Du moins au plus'}</button></div>{/if}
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
    <aside class="panel lire"><h2>Comment lire</h2><Sens {k} /><p>{SENS[K[k].ty].d}</p>
      <p><b class={b.haut.c}>Rang 1 : {deux ? 'le meilleur' : 'la valeur la plus haute'}.</b> {b.haut.t} : {b.haut.d}.</p>
      <p><b class={b.bas.c}>Dernier rang : {deux ? 'le pire' : 'la valeur la plus basse'}.</b> {b.bas.t} : {b.bas.d}.</p>
      <h3>Pourquoi c'est utile</h3><p>{m.w}</p>
      <p class="note">{grp ? `Valeur d’un groupe : ${K[k].gu ?? 'moyenne par député'}. Les non-inscrits ne forment pas un groupe et ne sont pas classés.` : 'À valeur égale, même rang. Députés en exercice ayant siégé pour au moins 1 000 scrutins. Les congés maladie et maternité ne sont pas publiés.'}</p>
    </aside>
  </div>
{:else}
  <div class="page">
    <nav class="som" bind:this={som} aria-label="Sommaire du palmarès">{#each plan as [f, lots]}
      <div class={{ on: actif === f }}><button class="fa" aria-current={actif === f ? 'true' : undefined} onclick={() => aller('f-' + f)} {@attach tip(A[f])}>{f}</button>
        <ul>{#each lots.flatMap((l) => l[2]) as x}<li><button onclick={() => aller('c-' + x)}><i class={SENS[K[x].ty].c} aria-hidden="true">{SENS[K[x].ty].i}</i>{def(x).s}</button></li>{/each}</ul></div>{/each}</nav>
    <div class="cq">{#each plan as [f, lots] (f)}
      <section class="fam" id="f-{f}" {@attach suivre(f)}><h2>{f}</h2><p>{INTRO[f][0]} <a href="#/comprendre?s={INTRO[f][1]}">Comprendre</a></p>
        {#each lots as [t, d, l] (t)}<h3 class="lot">{t} <span>{d}</span></h3>
          <div class="cartes">{#each l as x (x)}{#if !grp || gr}<Carte k={x} {pool} gr={grp ? gr : null} />{/if}{/each}</div>{/each}
      </section>{/each}</div>
  </div>
  <p class="lead fin">{grp ? 'Les non-inscrits ne forment pas un groupe et ne sont pas classés.' : 'Députés en exercice ayant siégé pour au moins 1 000 scrutins.'} Les congés maladie et maternité ne figurent pas dans les données ouvertes : un mauvais rang peut avoir une excellente raison. <a href="#/methode">Méthode</a></p>
{/if}
<style>
  .page { display: grid; grid-template-columns: 208px minmax(0, 1fr); gap: 30px; margin-top: 20px; } .fam { scroll-margin-top: 66px; } .fam + .fam { margin-top: 54px; } .fam h2 { font-size: 2rem; } .fam > p { color: var(--page-ink2); margin-top: 4px; }
  .lot { margin: 22px 0 10px; } .lot span { font: 400 .9rem var(--text); color: var(--page-ink2); } .fin { font-size: .9rem; margin-top: 30px; }
  .som { position: sticky; top: 62px; align-self: start; max-height: calc(100vh - 74px); overflow-y: auto; display: grid; gap: 10px; padding-bottom: 12px; } .som button { border: 0; background: none; padding: 3px 0; text-align: left; font-size: .84rem; line-height: 1.25; color: var(--page-ink2); display: flex; gap: 7px; } .som button:hover { color: var(--page-ink); text-decoration: underline; }
  .som .fa { font: 640 1.02rem var(--disp); color: var(--page-ink); } .som .on .fa { color: var(--page-link); } .som ul { list-style: none; margin: 0; padding: 0; } .som i { font-style: normal; font-weight: 700; width: 11px; flex: none; text-align: center; font-size: .75rem; line-height: 1.4; }
  .va { width: 34%; } .va .num { display: block; } .va i { display: block; height: 3px; border-radius: 0 2px 2px 0; margin-top: 3px; min-width: 1px; }
  .lire { align-self: start; display: grid; gap: 11px; justify-items: start; font-size: .92rem; position: sticky; top: 70px; } .pos { color: var(--pour); } .neg { color: var(--contre); }
  @media (max-width: 960px) { .page { grid-template-columns: minmax(0, 1fr); gap: 16px; } .som { top: 52px; z-index: 5; display: flex; gap: 18px; overflow-x: auto; max-height: none; background: var(--bg); border-bottom: 1px solid var(--page-line); padding: 6px 0; } .som ul { display: none; } .som .fa { padding: 6px 0; white-space: nowrap; } .fam { scroll-margin-top: 112px; } }
  @media (max-width: 960px) { .lire { order: -1; position: static; } } @media (max-width: 640px) { .ci { display: none; } }
</style>
