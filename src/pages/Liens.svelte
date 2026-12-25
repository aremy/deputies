<script>
  import Info from '../ui/Info.svelte'
  import Mot from '../ui/Mot.svelte'
  import { A } from '../lib/aide.js'
  import { app, G, ORDER, byId, load, setQuery } from '../lib/store.svelte.js'
  import { pc, int } from '../lib/fmt.js'
  import Matrix from '../ui/Matrix.svelte'
  import Dep from '../ui/Dep.svelte'
  import { tip } from '../ui/tip.svelte.js'
  let d = $state(null); load('reseau').then((x) => (d = x))
  const tabs = {
    copains: ['Complices transpartisans', 'Copains comme cochons', "Paires de groupes différents qui cosignent beaucoup plus de textes que la moyenne entre leurs deux groupes."],
    surprise: ['Votes étonnamment proches', 'Ils devraient se marier', "Paires de groupes différents dont l'accord dépasse le plus l'accord habituel entre leurs groupes."],
    volume: ['Cosignatures en volume', 'Signent tout ensemble', 'Paires de groupes différents ayant le plus de textes cosignés en commun.'],
    jumeaux: ['Jumeaux de vote', 'Un cerveau pour deux', 'Paires du même groupe aux votes les plus identiques (au moins 1 500 scrutins communs).'],
    brouilles: ['Faux frères', 'Même groupe, autre planète', 'Paires du même groupe qui votent le moins souvent pareil (au moins 1 500 scrutins communs).'],
    duels: ['Duels verbaux', 'Réglez ça dehors', "Qui interpelle le plus qui, entre groupes différents. Le premier interrompt le second."],
  }
  let t = $derived(tabs[app.route.q.vue] ? app.route.q.vue : 'copains'), n = $state(20), focus = $state(null)
  // Disposition en cercle par groupe : stable, lisible, sans simulation.
  let net = $derived.by(() => {
    if (!d) return null
    const ids = [...new Set(d.liens.flatMap((l) => [l[0], l[1]]))].sort((a, b) => G[byId[a].g].k - G[byId[b].g].k || byId[a].x - byId[b].x), N = ids.length, P = {}
    ids.forEach((u, i) => { const a = Math.PI - (Math.PI * 2 * (i + .5)) / N; P[u] = { u, a, x: 400 + 318 * Math.cos(a), y: 400 - 318 * Math.sin(a) } })
    const mx = Math.max(...d.liens.map((l) => l[2]))
    return { P, nodes: Object.values(P), links: d.liens.map(([a, b, c]) => ({ a, b, c, p: `M${P[a].x} ${P[a].y}Q400 400 ${P[b].x} ${P[b].y}`, w: .8 + 5 * Math.sqrt(c / mx) })) }
  })
  let near = $derived(focus && net ? new Set(net.links.filter((l) => l.a === focus || l.b === focus).flatMap((l) => [l.a, l.b])) : null)
</script>
<div class="head"><h1>{app.roast ? 'Copinages' : 'Liens entre députés'}</h1><p class="lead">{app.roast ? 'Ils s’écharpent à 15 h devant les caméras et cosignent à 18 h. On a les reçus.' : 'Cosignatures, votes et interruptions dessinent des proximités que les étiquettes ne montrent pas.'}</p></div>
{#if d}
<div class="grid side">
  <div class="panel"><header><h2>{app.roast ? tabs[t][1] : tabs[t][0]} <Info a={t} /></h2><p>{tabs[t][2]}</p></header>
    <div class="seg" style="margin-bottom:12px">{#each Object.entries(tabs) as [k, v]}<button class={{ on: t === k }} onclick={() => { setQuery({ vue: k }); n = 20 }} {@attach tip(A[k])}>{app.roast ? v[1] : v[0]}</button>{/each}</div>
    <div class="scroll paires"><table>
      {#if t === 'duels'}<thead><tr><th>Interrompt</th><th>Est interrompu</th><th class="r"><Mot k="inter">Interjections</Mot></th></tr></thead><tbody>{#each d.duels.slice(0, n) as [a, b, c]}<tr><td><Dep id={a} photo /></td><td><Dep id={b} photo /></td><td class="r num">{c}</td></tr>{/each}</tbody>
      {:else}<thead><tr><th>Député</th><th>Député</th><th class="r"><Mot a="cosignes">Textes cosignés</Mot></th><th class="r"><Mot a="identiques">Votes identiques</Mot></th>{#if t === 'surprise'}<th class="r"><Mot a="attendu">Attendu</Mot></th>{/if}{#if t === 'copains'}<th class="r"><Mot a="norme">Par rapport à la norme</Mot></th>{/if}<th></th></tr></thead><tbody>{#each d[t].slice(0, n) as p}<tr><td><Dep id={p.a} photo /></td><td><Dep id={p.b} photo /></td><td class="r num">{int(p.co)}</td><td class="r num">{pc(p.sim)}</td>{#if t === 'surprise'}<td class="r mut">{pc(p.att)}</td>{/if}{#if t === 'copains'}<td class="r mut">{p.lift.toLocaleString('fr-FR')} fois plus</td>{/if}<td class="r"><a href="#/duel/{p.a}/{p.b}">Comparer</a></td></tr>{/each}</tbody>{/if}
    </table></div>
    {#if (d[t]?.length ?? 0) > n}<button class="btn" style="margin-top:10px" onclick={() => (n += 40)}>Afficher la suite</button>{/if}</div>
  <div class="panel" style="align-self:start"><header><h2>Le réseau <Info a="reseau" /></h2><p>Les {d.liens.length} liens de cosignature les plus forts entre groupes différents. Survolez un nom.</p></header>
    {#if net}<svg viewBox="0 0 800 800" role="img" aria-label="Réseau de cosignatures entre groupes" onpointerleave={() => (focus = null)}>
      {#each net.links as l}<path d={l.p} stroke-width={l.w} class={{ off: near && l.a !== focus && l.b !== focus, hot: near && (l.a === focus || l.b === focus) }} {@attach tip({ t: `${byId[l.a].n} (${byId[l.a].g}) et ${byId[l.b].n} (${byId[l.b].g})`, l: [`${int(l.c)} textes cosignés ensemble`] })} />{/each}
      {#each net.nodes as p (p.u)}<a href="#/depute/{p.u}" tabindex="-1" onpointerenter={() => (focus = p.u)}><circle cx={p.x} cy={p.y} r="7" fill={G[byId[p.u].g].c} opacity={near && !near.has(p.u) ? .2 : 1} {@attach tip(`${byId[p.u].n} (${byId[p.u].g})`)} />{#if near?.has(p.u)}<text x={400 + 334 * Math.cos(p.a)} y={404 - 334 * Math.sin(p.a)} text-anchor={Math.cos(p.a) < 0 ? 'end' : 'start'}>{byId[p.u].nom}</text>{/if}</a>{/each}
      {#if !near}{#each ORDER as g}{const m = $derived(net.nodes.filter((p) => byId[p.u].g === g))}{#if m.length}{const a = $derived(m[m.length >> 1].a)}<text x={400 + 350 * Math.cos(a)} y={405 - 350 * Math.sin(a)} text-anchor="middle" class="gl">{g}</text>{/if}{/each}{/if}
    </svg>{/if}</div>
</div>
<section class="sect"><h2>{app.roast ? 'Qui paraphe avec qui' : 'Cosignatures entre groupes'} <Info a="cog" /></h2><div class="panel"><Matrix v={(p, q) => d.cog[G[p].k][G[q].k]} f={(x) => (x >= 1000 ? Math.round(x / 1000) + 'k' : x)} diag={false} rowLabel="paires signées" t={(p, q, x) => ({ t: `${p} et ${q}`, l: [`${int(x)} paires de cosignatures`] })} /></div></section>
{/if}
<style>svg { width: 100%; height: auto; overflow: visible; } path { fill: none; stroke: #7a88a3; opacity: .32; } path.off { opacity: .05; } path.hot { stroke: var(--accent); opacity: .85; } circle { stroke: var(--surface); stroke-width: 1.5; } text { font: 600 19px var(--text); fill: var(--ink); } .gl { font-size: 21px; } @media (max-width: 640px) { .paires :global(img) { display: none; } .paires :global(.dep) { display: grid; gap: 1px; } .paires td.mut { white-space: normal; } .paires td, .paires th { padding-left: 4px; padding-right: 4px; font-size: .82rem; } }</style>
