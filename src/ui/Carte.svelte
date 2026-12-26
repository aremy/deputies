<script>
  // Carte d'un classement. Deux bouts quand les deux veulent dire quelque chose, un seul sinon ; tous les groupes d'un coup pour les groupes.
  import { K, bouts, classer, classerG, extrait, def, aideRang, fmtG, seul } from '../lib/classements.js'
  import { tip } from './tip.svelte.js'
  import Info from './Info.svelte'
  import Dep from './Dep.svelte'
  import Bars from './Bars.svelte'
  import Sens from './Sens.svelte'
  let { k, pool = [], gr = null } = $props()
  let m = $derived(def(k)), b = $derived(bouts(k)), n = $derived(K[k].star ? 5 : 4), aide = $derived(aideRang(k, !!gr))
  let cl = $derived(gr ? classerG(gr, k) : classer(pool, k)), lien = $derived(`#/palmares/${k}${gr ? '?vue=groupes' : ''}`)
  // Un bout où tout le monde est à égalité n'apprend rien : on le résume en une ligne.
  let H = $derived(extrait(cl, false, n)), L = $derived(extrait(cl, true, n))
  let cotes = $derived(gr ? [] : [[b.haut, H], ...(seul(k) ? [] : [[b.bas, L]])].filter(([, e]) => !e.egal))
</script>
<article id="c-{k}" class={['panel', 'carte', { une: gr || cotes.length < 2 }]}>
  <header><h3><a href={lien} {@attach tip(aide)}>{m.s}</a> <Info c={aide} /></h3><Sens {k} /></header>
  {#if gr}
    <p class="bt"><b class={b.haut.c}>{b.haut.n}</b> {b.haut.t}</p>
    <Bars rows={cl.map((r) => ({ g: r.g, v: r.v, c: r.c }))} f={fmtG(k)} lab="54px" />
    {#if !seul(k)}<p class="bt"><b class={b.bas.c}>{b.bas.n}</b> {b.bas.t}</p>{/if}
    <p class="note">Valeur du groupe : {K[k].gu ?? 'moyenne par député'}.</p>
  {:else}
    <div class={{ deux: cotes.length > 1 }}>
      {#each cotes as [z, e]}
        <section><h4><b class={z.c}>{z.n}</b> {z.t}</h4>
          <ol>{#each e.rows as r, i}<li class={{ un: i === 0 && K[k].star }}><Dep id={r.id} photo={i === 0 && !!K[k].star} /><span class="num">{m.f(r.v)}</span></li>{/each}</ol>{#if e.reste}<p class="note">et {e.reste} autre{e.reste > 1 ? 's' : ''} à égalité</p>{/if}
        </section>
      {:else}<p class="note">Trop de députés à égalité aux deux bouts pour en citer quelques-uns.</p>{/each}
    </div>
    <p class="note"><a href={lien}>Classement complet ({cl.length})</a>{#if L.egal > 1}<br />{L.egal} députés sont à {m.f(L.v)}.{/if}</p>
  {/if}
</article>
<style>
  .carte { padding: 16px 18px; display: grid; gap: 11px; align-content: start; scroll-margin-top: 118px; } header { display: flex; justify-content: space-between; align-items: start; gap: 6px 10px; margin: 0; flex-wrap: wrap; }
  h3 { font-size: 1.12rem; } h3 a { text-decoration: none; } h3 a:hover { text-decoration: underline; }
  .deux { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 12px 22px; } h4 { margin: 0 0 6px; font: 500 .82rem/1.3 var(--text); color: var(--ink2); padding-bottom: 6px; border-bottom: 1px solid var(--line); } h4 b, .bt b { display: block; font-size: .9rem; }
  .pos { color: var(--pour); } .neg { color: var(--contre); } .neu { color: var(--ink); }
  ol { list-style: none; margin: 0; padding: 0; } li { display: flex; justify-content: space-between; align-items: center; gap: 8px; font-size: .87rem; line-height: 1.25; padding: 3px 0; } li.un { font-size: .95rem; padding-bottom: 5px; } .bt { font-size: .82rem; color: var(--ink2); }
  @media (max-width: 560px) { .deux { grid-template-columns: minmax(0, 1fr); } }
</style>
