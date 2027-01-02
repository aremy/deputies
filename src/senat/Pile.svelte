<script>
  // Barres empilées par groupe : rows = [{ k, h?, n, g: [[sigle, nombre]] }]
  import { G } from '../lib/store.svelte.js'
  import { int, pc } from '../lib/fmt.js'
  import { tip } from '../ui/tip.svelte.js'
  import { ORDRE } from './senat.svelte.js'
  import Gr from '../ui/Gr.svelte'
  let { rows, lab = '190px', legende = true } = $props()
  let top = $derived(Math.max(...rows.map((r) => r.n), 1)), vus = $derived(ORDRE.filter((g) => rows.some((r) => r.g.some(([h]) => h === g))))
</script>
{#if legende}<p class="leg">{#each vus as g}<Gr {g} />{/each}</p>{/if}
<div class="p" style="--l:{lab}">
  {#each rows as r}{@const t = r.g.reduce((a, [, n]) => a + n, 0)}
    <div class="k">{#if r.h}<a href={r.h}>{r.k}</a>{:else}{r.k}{/if}</div>
    <div class="t"><div class="b" style="width:calc((100% - 58px) * {r.n / top})">{#each r.g as [g, n]}<i style="flex:{n};background:{G[g].c}" {@attach tip({ t: `${r.k} : ${G[g].n}`, l: [`${int(n)}, soit ${pc((100 * n) / t)}`] })}></i>{/each}</div><span>{int(r.n)}</span></div>
  {/each}
</div>
<style>
  .leg { display: flex; flex-wrap: wrap; gap: 3px 12px; margin-bottom: 12px; max-width: none; } .p { display: grid; grid-template-columns: var(--l) minmax(0, 1fr); gap: 7px 12px; align-items: center; font-size: .87rem; }
  .k { line-height: 1.25; overflow-wrap: anywhere; } .t { display: flex; align-items: center; gap: 7px; } .b { display: flex; gap: 1px; height: 15px; min-width: 12px; overflow: hidden; } .b i { min-width: 1px; } .b i:last-child { border-radius: 0 4px 4px 0; } span { color: var(--ink2); font-size: .82rem; }
  @media (max-width: 560px) { .p { grid-template-columns: minmax(0, 1fr); gap: 2px; } .t { margin-bottom: 8px; } }
</style>
