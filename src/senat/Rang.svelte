<script>
  // Carte d'un classement de sénateurs, sur le modèle de ui/Carte.svelte.
  import { extrait, SENS } from '../lib/classements.js'
  import { I, bouts, classer, aideRang, seul } from './indic.js'
  import { tip } from '../ui/tip.svelte.js'
  import Info from '../ui/Info.svelte'
  import Sen from './Sen.svelte'
  let { k, pool } = $props()
  let m = $derived(I[k]), b = $derived(bouts(k)), n = $derived(m.star ? 5 : 4), s = $derived(SENS[m.ty]), cl = $derived(classer(pool, k)), lien = $derived(`#/senat/palmares/${k}`)
  let H = $derived(extrait(cl, false, n)), L = $derived(extrait(cl, true, n))
  let cotes = $derived([[b.haut, H], ...(seul(k) ? [] : [[b.bas, L]])].filter(([, e]) => !e.egal))
</script>
<article class={['panel', 'carte', { une: cotes.length < 2 }]}>
  <header><h3><a href={lien} {@attach tip(aideRang(k))}>{m.s}</a> <Info c={aideRang(k)} /></h3><span class={['sens', s.c]} title={s.d}><i aria-hidden="true">{s.i}</i>{s.t}</span></header>
  <div class={{ deux: cotes.length > 1 }}>
    {#each cotes as [z, e]}
      <section><h4><b class={z.c}>{z.n}</b> {z.t}</h4>
        <ol>{#each e.rows as r, i}<li class={{ un: i === 0 && m.star }}><Sen id={r.id} photo={i === 0 && !!m.star} /><span class="num">{m.f(r.v)}</span></li>{/each}</ol>{#if e.reste}<p class="note">et {e.reste} autre{e.reste > 1 ? 's' : ''} à égalité</p>{/if}
      </section>
    {:else}<p class="note">Trop de sénateurs à égalité aux deux bouts pour en citer quelques-uns.</p>{/each}
  </div>
  <p class="note"><a href={lien}>Classement complet ({cl.length})</a>{#if L.egal > 1}<br />{L.egal} sénateurs sont à {m.f(L.v)}.{/if}</p>
</article>
<style>
  .carte { padding: 16px 18px; display: grid; gap: 11px; align-content: start; } header { display: flex; justify-content: space-between; align-items: start; gap: 6px 10px; margin: 0; flex-wrap: wrap; }
  h3 { font-size: 1.12rem; } h3 a { text-decoration: none; } h3 a:hover { text-decoration: underline; }
  .deux { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 12px 22px; } h4 { margin: 0 0 6px; font: 500 .82rem/1.3 var(--text); color: var(--ink2); padding-bottom: 6px; border-bottom: 1px solid var(--line); } h4 b { display: block; font-size: .9rem; }
  .sens { display: inline-flex; gap: 5px; align-items: center; font: 600 .74rem/1.2 var(--text); padding: 3px 8px; border-radius: 4px; white-space: nowrap; background: var(--sunk); color: var(--ink2); } .sens i { font-style: normal; font-size: .8em; }
  .pos { color: var(--pour); } .neg { color: var(--contre); } .neu { color: var(--ink); }
  ol { list-style: none; margin: 0; padding: 0; } li { display: flex; justify-content: space-between; align-items: center; gap: 8px; font-size: .87rem; line-height: 1.25; padding: 3px 0; } li.un { font-size: .95rem; padding-bottom: 5px; }
  @media (max-width: 560px) { .deux { grid-template-columns: minmax(0, 1fr); } }
</style>
