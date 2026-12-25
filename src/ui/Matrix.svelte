<script>
  // Matrice groupe × groupe. v(a, b) → nombre ou null ; échelle séquentielle à une teinte.
  import { G, ORDER } from '../lib/store.svelte.js'
  import { tip } from './tip.svelte.js'
  let { v, f = (x) => x, t = () => null, lo = null, hi = null, rowLabel = '', colLabel = '', groups = ORDER.filter((g) => g !== 'NI'), diag = true, onpick = null } = $props()
  let vals = $derived(groups.flatMap((a) => groups.filter((b) => diag || a !== b).map((b) => v(a, b))).filter((x) => x != null))
  let mn = $derived(lo ?? Math.min(...vals)), mx = $derived(hi ?? Math.max(...vals))
  const mix = (q) => `color-mix(in oklab, #1f4b8f ${Math.round(q * 100)}%, #f2f5fa)`
</script>
<div class="scroll">
  <table>
    <thead><tr><th class="c">{rowLabel}{#if colLabel}<br />{colLabel}{/if}</th>{#each groups as b}<th style="--c:{G[b].c}"><i></i>{b}</th>{/each}</tr></thead>
    <tbody>
      {#each groups as a}
        <tr><th scope="row" style="--c:{G[a].c}"><i></i>{a}</th>
          {#each groups as b}
            {const x = $derived(a === b && !diag ? null : v(a, b))}
            {const q = $derived(x == null ? 0 : Math.max(0, Math.min(1, (x - mn) / (mx - mn || 1))))}
            <td>{#if x != null}<button style="background:{mix(q)};color:{q > .52 ? '#fff' : '#18233f'}" {@attach tip(t(a, b, x))} onclick={() => onpick?.(a, b)}>{f(x)}</button>{/if}</td>
          {/each}
        </tr>
      {/each}
    </tbody>
  </table>
</div>
<style>
  table { font-size: .8rem; table-layout: fixed; min-width: 560px; } th, td { border: 0; padding: 1px; text-align: center; vertical-align: middle; } th { font-size: .75rem; } .c { text-align: left; font-weight: 400; line-height: 1.2; }
  tbody th { text-align: left; white-space: nowrap; } i { display: inline-block; width: 7px; height: 7px; background: var(--c); border-radius: 2px; margin-right: 4px; }
  button { width: 100%; height: 30px; border: 0; border-radius: 3px; font-size: .8rem; padding: 0; }
</style>
