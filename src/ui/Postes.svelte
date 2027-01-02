<script>
  // Liste de postes à ouvrir : rows = [{ k, n, v, c?, h?, x? }]. c : répartition par caisse (barre empilée) ; x : mention à droite.
  import { CAISSES } from '../lib/budget.js'
  import { pc } from '../lib/fmt.js'
  import { tip } from './tip.svelte.js'
  let { rows, f, total } = $props()
  let top = $derived(Math.max(...rows.map((r) => r.v ?? 0), 1e-9))
  const parts = (r) => (r.c ? Object.keys(CAISSES).filter((k) => r.c[k] > 0).map((k) => [k, r.c[k]]) : [])
  const info = (r) => () => ({ t: r.n, l: [`${f(r.v)}, soit ${pc((100 * r.v) / total)} de l'ensemble affiché`, ...parts(r).map(([k, v]) => `${CAISSES[k].n} : ${f(v)}`)] })
</script>
{#snippet corps(r)}
  <span class="n">{r.n}</span><span class="v">{f(r.v)}{#if r.x}<small>{r.x}</small>{/if}</span>
  <span class="b"><span style="width:{Math.max(0.3, (100 * Math.max(0, r.v ?? 0)) / top)}%">{#if r.c}{#each parts(r) as [k, v] (k)}<i style="flex:{v};background:{CAISSES[k].c}"></i>{/each}{:else}<i style="flex:1"></i>{/if}</span></span>
{/snippet}
<ul>
  {#each rows as r (r.k)}
    <li {@attach tip(info(r))}>{#if r.h}<a href={r.h}>{@render corps(r)}</a>{:else}<div>{@render corps(r)}</div>{/if}</li>
  {/each}
</ul>
<style>
  ul { list-style: none; margin: 0; padding: 0; }
  li > * { display: grid; grid-template-columns: minmax(0, 1fr) auto; gap: 5px 14px; align-items: baseline; padding: 9px 26px 10px 8px; border-bottom: 1px solid var(--line2); text-decoration: none; position: relative; } li:last-child > * { border: 0; }
  a:hover { background: var(--sunk); } a:hover .n { text-decoration: underline; } a::after { content: '›'; position: absolute; right: 9px; top: 7px; font-size: 1.15rem; color: var(--ink2); }
  .n { font-weight: 550; overflow-wrap: anywhere; } .v { font-weight: 600; text-align: right; } small { display: block; font-weight: 400; color: var(--ink2); font-size: .78rem; }
  .b { grid-column: 1 / -1; } .b > span { display: flex; gap: 2px; height: 10px; border-radius: 0 4px 4px 0; overflow: hidden; } i { background: var(--bar); min-width: 1px; }
</style>
