<script>
  import { app, scrutins, load } from '../lib/store.svelte.js'
  import { plain, day } from '../lib/fmt.js'
  import Gr from './Gr.svelte'
  import { evenement } from '../lib/audience.svelte.js'
  let q = $state(''), sc = $state([]), sen = $state([]), sel = $state(0), dlg
  scrutins().then((s) => (sc = s.list))
  load('hatvp').then((h) => (sen = h.senateurs))
  let res = $derived.by(() => {
    const w = plain(q).split(' ').filter(Boolean)
    if (!w.length) return []
    const hit = (s) => { const p = plain(s); return w.every((x) => p.includes(x)) }
    const d = app.deps.filter((x) => hit(`${x.n} ${x.dep} ${x.ndep}`)).sort((a, b) => b.actif - a.actif).slice(0, 8).map((x) => ({ h: `#/depute/${x.id}`, t: x.n, g: x.g, s: `${x.dep} (${x.ndep})${x.actif ? '' : ', ne siège plus'}` }))
    const e = sen.filter((x) => x[6] && hit(x[1])).slice(0, 3).map((x) => ({ h: `#/senateur/${x[0]}`, t: x[1], s: `Sénat, ${x[2]}, ${x[3]}` }))
    const s = q.length > 2 ? sc.filter((x) => String(x.n) === q || hit(x.t + ' ' + x.texte)).slice(-6).reverse().map((x) => ({ h: `#/scrutin/${x.n}`, t: x.t, s: `Scrutin ${x.n}, ${day(x.d)}. ${x.texte}` })) : []
    return [...d, ...e, ...s]
  })
  $effect(() => { q; sel = 0 })
  $effect(() => { dlg.showModal() })
  const close = () => (app.search = false)
  // On compte le type de résultat ouvert, jamais lequel ni les mots cherchés.
  const suivi = (h) => evenement('search_result_opened', { search_result_type: h.split('/')[1] })
  function key(e) {
    if (e.key === 'ArrowDown') { sel = Math.min(sel + 1, res.length - 1); e.preventDefault() }
    if (e.key === 'ArrowUp') { sel = Math.max(sel - 1, 0); e.preventDefault() }
    if (e.key === 'Enter' && res[sel]) { suivi(res[sel].h); location.hash = res[sel].h; close() }
  }
</script>
<dialog bind:this={dlg} onclose={close} onclick={(e) => e.target === dlg && close()} aria-label="Recherche">
  <input type="search" bind:value={q} onkeydown={key} placeholder="Un nom, un département, un texte de loi…" aria-label="Rechercher" />
  <ul>
    {#each res as r, i}<li><a class={{ on: i === sel }} href={r.h} onclick={() => { suivi(r.h); close() }}><span>{r.t}{#if r.g}&ensp;<Gr g={r.g} />{/if}</span><small>{r.s}</small></a></li>{/each}
    {#if q.length > 1 && !res.length}<li class="no">Aucun résultat. Essayez un nom de famille ou un mot du titre d'un texte.</li>{/if}
  </ul>
</dialog>
<style>
  dialog { width: min(620px, 94vw); border: 0; border-radius: 12px; padding: 10px; margin-top: 11vh; color: var(--ink); background: var(--surface); max-height: 76vh; overflow: auto; } dialog::backdrop { background: rgb(24 35 63 / .5); }
  input { width: 100%; font-size: 1.1rem !important; padding: 12px 14px !important; border: 0 !important; background: var(--sunk) !important; }
  ul { list-style: none; margin: 6px 0 0; padding: 0; } li a { display: grid; padding: 8px 14px; border-radius: 6px; text-decoration: none; } li a.on, li a:hover { background: var(--sunk); } small, .no { color: var(--ink2); } .no { padding: 14px; }
</style>
