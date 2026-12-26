<script>
  // Où se trouve la circonscription d'un député : en France, puis dans son département.
  import { app } from '../lib/store.svelte.js'
  import { carte, zone, nomCirco, metropole, PETITE, ETRANGER } from '../lib/geo.js'
  import { int } from '../lib/fmt.js'
  import { tip } from './tip.svelte.js'
  import France from './France.svelte'
  let { x } = $props()
  let geo = $state.raw(null), g = $state(null), cadre = $state('0 0 1000 1000'); carte().then((c) => (geo = c)).catch(() => {})
  let id = $derived(zone(x, 'circo')), vue = $derived(geo && geo.vues[PETITE.includes(x.ndep) ? 'paris' : metropole(x) ? 'metro' : x.ndep])
  let circos = $derived(vue ? Object.entries(vue.c).filter(([k]) => k.startsWith(x.ndep + '-')) : [])
  const par = $derived(Object.fromEntries(app.deps.filter((y) => y.actif && y.ndep === x.ndep).map((y) => [zone(y, 'circo'), y])))
  $effect(() => { if (circos.length && g) { const b = g.getBBox(), m = Math.max(b.width, b.height) * .04; cadre = [b.x - m, b.y - m, b.width + 2 * m, b.height + 2 * m].join(' ') } })
  let km = $derived(geo?.dist[id])
  let ou = $derived(x.ndep === ETRANGER ? 'Cette circonscription regroupe des Français établis hors de France.' : km == null ? '' : km < 30 ? `À ${km} km du centre de Paris, à vol d’oiseau.` : `À ${int(km)} km de Paris, à vol d’oiseau.`)
</script>
{#if geo}
<div class="panel sit"><header><h3>Sa circonscription</h3><p>{nomCirco(x)}. {ou}{vue ? '' : ' Ses contours ne figurent pas dans le fichier officiel.'}</p></header>
  {#if vue}<div class={{ deux: metropole(x) }}>
    {#if metropole(x)}<div class="fr"><France {geo} niveau="dep" mini fond={(d) => (d === x.ndep ? 'var(--accent)' : '#ccd5e3')} label="{x.dep} sur la carte de France" /></div>{/if}
    <svg viewBox={cadre} role="group" aria-label="Circonscriptions : {x.dep}"><g bind:this={g}>
      {#each circos as [k, d] (k)}{@const y = par[k]}{#if y && k !== id}<a href="#/depute/{y.id}" aria-label="{nomCirco(y)} : {y.n}" {@attach tip({ t: nomCirco(y), l: [`${y.n} (${y.g})`] })}><path {d} /></a>{:else}<path {d} class={{ on: k === id }} {@attach tip({ t: k === id ? nomCirco(x) : 'Siège vacant', l: [k === id ? `${x.n} (${x.g})` : 'Aucun député en exercice'] })} />{/if}{/each}
    </g></svg></div>
    <p class="note">{circos.length > 1 ? 'En rouge, sa circonscription. Les autres mènent à leur député.' : 'Ce département n’a qu’une circonscription.'} <a href="#/cartes/part?n=circo&z={id}">Comparer sur la carte de France</a></p>{/if}
</div>
{/if}
<style>
  .sit { display: grid; gap: 10px; align-content: start; } .sit header { margin: 0; } .deux { display: grid; grid-template-columns: 280px minmax(0, 1fr); gap: 24px; align-items: center; } @media (max-width: 640px) { .deux { grid-template-columns: minmax(0, 1fr); } .fr { max-width: 260px; margin: 0 auto; } } .sit svg { width: 100%; height: 270px; }
  path { fill: #ccd5e3; stroke: #fff; stroke-width: 1.2px; vector-effect: non-scaling-stroke; } a:hover path, a:focus-visible path { fill: #93a7c9; } path.on { fill: var(--accent); }
</style>
