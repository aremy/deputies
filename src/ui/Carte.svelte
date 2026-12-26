<script>
  // Carte d'un classement : les deux bouts pour les députés, les onze groupes d'un coup pour les groupes.
  import { K, bouts, classer, classerG, extrait, def, aideRang, fmtG } from '../lib/classements.js'
  import { tip } from './tip.svelte.js'
  import Info from './Info.svelte'
  import Dep from './Dep.svelte'
  import Bars from './Bars.svelte'
  import Sens from './Sens.svelte'
  let { k, pool = [], gr = null, n = null } = $props()
  let m = $derived(def(k)), b = $derived(bouts(k)), q = $derived(n ?? (K[k].star ? 5 : 3)), aide = $derived(aideRang(k, !!gr))
  let cl = $derived(gr ? classerG(gr, k) : classer(pool, k))
  let lien = $derived(`#/palmares/${k}${gr ? '?vue=groupes' : ''}`)
</script>
<article class={['panel', 'carte', { star: K[k].star }]}>
  <header><h3><a href={lien} {@attach tip(aide)}>{m.s}</a> <Info c={aide} /></h3><Sens {k} /></header>
  {#if gr}
    <p class="bt"><b class={b.debut.c}>{b.debut.n}</b> {b.debut.t.toLowerCase()}</p>
    <Bars rows={cl.map((r) => ({ g: r.g, v: r.v, c: r.c }))} f={fmtG(k)} lab="58px" />
    <p class="bt"><b class={b.fin.c}>{b.fin.n}</b> {b.fin.t.toLowerCase()}</p>
    <p class="note">Valeur du groupe : {K[k].gu ?? 'moyenne par député'}.</p>
  {:else}
    <div class="deux">
      {#each [[b.debut, false], [b.fin, true]] as [z, fin]}{const e = $derived(extrait(cl, fin, q))}
        <section><h4><b class={z.c}>{z.n}</b> {z.t}</h4>
          {#if e.egal}<p class="eg"><strong class="num">{m.f(e.v)}</strong> pour {e.egal} députés à égalité</p>
          {:else}<ol>{#each e.rows as r, i}<li class={{ un: i === 0 && K[k].star }}><Dep id={r.id} photo={i === 0 && !!K[k].star} /><span class="num">{m.f(r.v)}</span></li>{/each}</ol>{#if e.reste}<p class="note">et {e.reste} autre{e.reste > 1 ? 's' : ''} à égalité</p>{/if}{/if}
        </section>
      {/each}
    </div>
    <p class="note"><a href={lien}>Classement complet ({cl.length})</a></p>
  {/if}
</article>
<style>
  .carte { padding: 16px 18px; display: grid; gap: 12px; align-content: start; } header { display: flex; justify-content: space-between; align-items: start; gap: 10px; margin: 0; flex-wrap: wrap; }
  h3 a { text-decoration: none; } h3 a:hover { text-decoration: underline; } .star h3 { font-size: 1.25rem; }
  .deux { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 12px 24px; } h4 { margin: 0 0 6px; font: 500 .82rem/1.3 var(--text); color: var(--ink2); padding-bottom: 6px; border-bottom: 1px solid var(--line); } h4 b { display: block; font-size: .92rem; }
  .pos { color: var(--pour); } .neg { color: var(--contre); } .neu { color: var(--ink); }
  ol { list-style: none; margin: 0; padding: 0; } li { display: flex; justify-content: space-between; align-items: center; gap: 8px; font-size: .87rem; line-height: 1.25; padding: 3px 0; } li.un { font-size: .97rem; padding-bottom: 5px; }
  .eg { font-size: .87rem; color: var(--ink2); } .eg strong { color: var(--ink); font-size: 1.15rem; } .bt { font-size: .82rem; color: var(--ink2); }
  @media (max-width: 560px) { .deux { grid-template-columns: minmax(0, 1fr); } }
</style>
