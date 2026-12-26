<script>
  // Carte de France : fond(id) → couleur ou null (hachuré), aide(id) → infobulle. mini : métropole seule, sans interaction.
  import { SANS, ETRANGER, NIVEAUX } from '../lib/geo.js'
  import { tip } from './tip.svelte.js'
  let { geo, niveau = 'dep', fond, aide = null, choisir = null, sel = null, mini = false, label } = $props()
  const u = $props.id(), CASES = [['Autres outre-mer', SANS, 1162], ['Français de l’étranger', [ETRANGER], 1232]]
  const NOMS = { paris: ['Paris et petite couronne', 0, 978], 971: ['Guadeloupe', 372, 978], 972: ['Martinique', 545, 978], 973: ['Guyane', 720, 978], 974: ['La Réunion', 372, 1142], 976: ['Mayotte', 545, 1142] }
  let c = $derived(NIVEAUX[niveau][0]), vues = $derived(mini ? ['metro'] : Object.keys(geo.vues).filter((v) => v !== 'paris' || niveau !== 'reg'))
  // Une case par siège, ou par territoire selon le niveau. Les régions d'outre-mer et de l'étranger portent leur propre nom.
  const SIEGES = { 975: 1, 977: 1, 986: 1, 987: 3, 988: 2, [ETRANGER]: 11 }
  const REG = { 975: 'Saint-Pierre-et-Miquelon', 977: 'Saint-Barthélemy et Saint-Martin', 986: 'Wallis-et-Futuna', 987: 'Polynésie française', 988: 'Nouvelle-Calédonie', [ETRANGER]: 'Français établis hors de France' }
  let cases = $derived(CASES.map(([t, l, y]) => [t, y, l.flatMap((d) => (niveau === 'circo' ? Array.from({ length: SIEGES[d] }, (_, i) => `${d}-${i + 1}`) : [niveau === 'dep' ? d : REG[d]]))]))
  const clic = (id) => choisir && (() => choisir(id))
</script>
<svg viewBox={mini ? '0 0 1000 960' : '0 0 1000 1275'} role="img" aria-label={label} class={{ mini, vif: choisir }}>
  <defs><pattern id="h{u}" width="90" height="90" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="90" height="90" fill="#f3f5f8" /><line x1="0" x2="0" y1="0" y2="90" stroke="#b9c2d0" stroke-width="42" /></pattern></defs>
  {#snippet forme(id, d)}
    <!-- Le choix d'une zone existe aussi au clavier, dans le menu et le tableau : ces tracés sont un raccourci à la souris ou au doigt. -->
    <path {d} role="presentation" fill={fond(id) ?? `url(#h${u})`} onclick={clic(id)} {@attach aide && tip(() => aide(id))} />
  {/snippet}
  {#each vues as v (v)}{@const V = geo.vues[v]}
    <g transform="scale(.1)">
      {#each Object.entries(V[c]) as [id, d] (id)}{@render forme(id, d)}{/each}
      {#if c === 'c'}{#each Object.values(V.d) as d}<path class="lim" {d} />{/each}{/if}
      {#if sel && V[c][sel]}<path class="sel" d={V[c][sel]} />{/if}
    </g>
    {#if !mini && NOMS[v]}<text x={NOMS[v][1]} y={NOMS[v][2]}>{NOMS[v][0]}</text>{/if}
  {/each}
  {#if !mini}{#each cases as [t, y, l]}
    <text x="690" {y}>{t}</text>
    <g transform="scale(.1)">{#each l as id, i (id)}{@const d = `M${6900 + i * 280},${y * 10 + 100}h230v230h-230z`}{@render forme(id, d)}{#if sel === id}<path class="sel" {d} />{/if}{/each}</g>
  {/each}{/if}
</svg>
<style>
  svg { display: block; width: 100%; height: auto; } path { stroke: #fff; stroke-width: .7px; vector-effect: non-scaling-stroke; stroke-linejoin: round; } .vif path:not(.lim, .sel) { cursor: pointer; } .vif path:not(.lim, .sel):hover { stroke: var(--ink); stroke-width: 1.6px; }
  .lim { fill: none; stroke: #fff; stroke-width: 1.5px; pointer-events: none; } .sel { fill: none; stroke: var(--accent); stroke-width: 3px; pointer-events: none; } text { font: 500 19px var(--text); fill: var(--ink2); } .mini path { stroke-width: .4px; pointer-events: none; }
</style>
