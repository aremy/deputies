<script>
  // Podium à trois marches, pour des députés ou des groupes.
  import { byId, G } from '../lib/store.svelte.js'
  import { url } from '../lib/fmt.js'
  let { ex, ton, f } = $props()
  let l = $derived([1, 0, 2].map((i) => ex.rows[i] && { ...ex.rows[i], i }).filter(Boolean))
</script>
{#if ex.egal}
  <div class="eg"><b class="num">{ex.egal}</b><p>à égalité sur la première marche, avec {f(ex.v)}. Le podium s'effondre sous leur poids.</p></div>
{:else}
  <ol class={['pod', ton]}>{#each l as r (r.id)}
    <li style="order:{[2, 1, 3][r.i]}" class="m{r.i}">
      {#if r.g}<span class="ph" style="background:{r.c}">{r.g}</span><a href="#/groupes/{r.g}">{G[r.g].n}</a>
      {:else}{#key r.id}<img class="ph" src={url.photo(r.id)} alt="" onerror={(e) => (e.currentTarget.style.visibility = 'hidden')} />{/key}<a href="#/depute/{r.id}">{byId[r.id].n}</a><small>{byId[r.id].g}</small>{/if}
      <div class="ma"><b class="num">{f(r.v)}</b><span>{r.i + 1}</span></div>
    </li>{/each}</ol>
{/if}
<style>
  .pod { list-style: none; margin: 0; padding: 0; display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); align-items: end; gap: 3px; min-height: 300px; } li { display: grid; justify-items: center; text-align: center; gap: 2px; min-width: 0; }
  .ph { width: 64px; height: 64px; border-radius: 50%; object-fit: cover; display: grid; place-items: center; color: #fff; font: 700 .95rem var(--disp); background: var(--line); } .m0 .ph { width: 84px; height: 84px; }
  a { font-weight: 600; font-size: .88rem; line-height: 1.2; text-decoration: none; margin-top: 5px; overflow-wrap: anywhere; } a:hover { text-decoration: underline; } small { color: var(--ink2); font-weight: 600; }
  .ma { width: 100%; margin-top: 6px; color: #fff; background: var(--t); display: flex; flex-direction: column; align-items: center; justify-content: space-between; padding: 9px 4px 7px; border-radius: 4px 4px 0 0; } .ma b { font-size: 1.12rem; } .ma span { font: 800 1.5rem/1 var(--disp); }
  .m0 .ma { height: 128px; } .m1 .ma { height: 96px; } .m2 .ma { height: 74px; } .pos { --t: var(--pour); } .neg { --t: var(--contre); }
  .eg { display: grid; place-content: center; justify-items: center; text-align: center; min-height: 300px; gap: 4px; } .eg b { font-size: 4rem; line-height: 1; } .eg p { max-width: 30ch; color: var(--ink2); }
</style>
