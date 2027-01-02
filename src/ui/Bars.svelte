<script>
  // Barres horizontales : rows = [{ k, v, c?, h?, t? }]
  import { tip } from './tip.svelte.js'
  import Mot from './Mot.svelte'
  import { sort } from '../lib/aide.js'
  import Gr from './Gr.svelte'
  let { rows, f = (v) => v, max = null, lab = '110px' } = $props()
  // Place du chiffre, réservée pour que les barres gardent leurs proportions quand la colonne est étroite.
  let place = $derived(12 + 7.4 * Math.max(0, ...rows.map((r) => String(f(r.v)).length)))
  let top = $derived(max ?? Math.max(...rows.map((r) => r.v ?? 0), 1e-9))
</script>
<div class="b" style="--l:{lab}">
  {#each rows as r}
    <div class="k">{#if r.g}<Gr g={r.g} link />{:else if r.h}<a href={r.h}>{r.k}</a>{:else if sort(r.k)}<Mot c={sort(r.k)}>{r.k}</Mot>{:else}{r.k}{/if}</div>
    <div class="t" {@attach tip(r.t)}><i style="width:calc(min(82%, 100% - {place}px) * {Math.max(0, (r.v ?? 0) / top)});background:{r.c ?? 'var(--bar)'}"></i><span>{f(r.v)}</span></div>
  {/each}
</div>
<style>
  .b { display: grid; grid-template-columns: var(--l) minmax(0, 1fr); gap: 5px 10px; align-items: center; font-size: .87rem; }
  .k { overflow-wrap: anywhere; line-height: 1.25; } .t { display: flex; align-items: center; gap: 7px; } i { flex: none; height: 13px; border-radius: 0 4px 4px 0; min-width: 2px; } span { font-size: .82rem; white-space: nowrap; color: var(--ink2); }
</style>
