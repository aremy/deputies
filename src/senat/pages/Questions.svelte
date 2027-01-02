<script>
  import { int, pc } from '../../lib/fmt.js'
  import { lire } from '../senat.svelte.js'
  import { A, aide, I, vivier, classer } from '../indic.js'
  import Info from '../../ui/Info.svelte'
  import Mot from '../../ui/Mot.svelte'
  import Sen from '../Sen.svelte'
  import Pile from '../Pile.svelte'
  let d = $state.raw(null), tri = $state(2); lire('questions').then((x) => (d = x))
  const cl = classer(vivier(), 'qer')
  const jours = (v) => (v == null ? 'n.d.' : `${int(v)} jours`)
  const cols = [[1, 'Questions', int, { t: 'Questions reçues', l: ['Questions écrites de plus de deux mois adressées à ce ministère.'], w: 'Un ministère très sollicité a plus de mal à suivre.' }], [2, 'Répondues', pc, A.repondu], [3, 'En deux mois', pc, A.delai], [4, 'Délai médian', jours, { t: 'Délai médian', l: ['La moitié des réponses publiées est arrivée plus vite, l’autre moitié plus tard. Les questions sans réponse n’entrent pas dans ce calcul.'], w: 'Donne une idée réaliste de l’attente quand une réponse finit par venir.' }]]
</script>
<div class="head"><h1>Questions au Gouvernement</h1><p class="lead">Les sénateurs relaient par écrit les problèmes de leurs territoires. Les ministres ont deux mois pour répondre.</p></div>
{#if d}
<div class="panel cles">
  <div><b class="num">{int(d.n.QE)}</b><span>questions écrites depuis octobre 2023</span></div><div><b class="num">{pc(d.tout[1])}</b><span>ont reçu une réponse <Info c={A.repondu} /></span></div><div><b class="num">{pc(d.tout[2])}</b><span>dans le délai de deux mois <Info c={A.delai} /></span></div><div><b class="num">{jours(d.tout[3])}</b><span>d'attente médiane quand la réponse arrive</span></div><div><b class="num">{int(d.n.QG)}</b><span>questions d'actualité posées en séance, et {int(d.n.QOSD)} questions orales</span></div></div>
<section class="sect"><h2>Quels ministères répondent ?</h2><p>Ministères ayant reçu au moins 100 questions. Les noms changent à chaque gouvernement : un même domaine peut apparaître plusieurs fois, et une question reste parfois sans réponse parce que le gouvernement est tombé.</p>
  <div class="controls"><label>Trier par <select bind:value={tri}>{#each cols as [i, n]}<option value={i}>{n.toLowerCase()}</option>{/each}</select></label></div>
  <div class="panel flat"><div class="scroll"><table><thead><tr><th>Ministère</th>{#each cols as [i, n, , c]}<th class="r"><Mot {c}>{n}</Mot></th>{/each}</tr></thead><tbody>{#each d.ministeres.toSorted((a, b) => b[tri] - a[tri]) as r}<tr><td>{r[0]}</td>{#each cols as [i, , f]}<td class="r">{#if i === 2}<i style="width:{r[2] * .7}px"></i>{/if}{f(r[i])}</td>{/each}</tr>{/each}</tbody></table></div></div></section>
<div class="grid side" style="margin-top:30px">
  <div class="panel"><header><h2>Sujets des questions</h2><p>Questions de toutes natures, par groupe.</p></header><Pile rows={d.rubriques.map(([k, n, g]) => ({ k, n, g }))} /></div>
  <div class="panel"><header><h2>Écrivent le plus <Info c={aide('qer')} /></h2><p>Questions écrites par mois de mandat.</p></header><ul class="list">{#each cl.slice(0, 12) as r}<li class="row"><Sen id={r.id} /><span class="num">{I.qer.f(r.v)}</span></li>{/each}</ul><p class="note"><a href="#/senat/palmares/qer">Classement complet</a></p></div>
</div>
{/if}
<style>.cles { display: grid; grid-template-columns: repeat(auto-fit, minmax(190px, 1fr)); gap: 16px; } .cles div { display: grid; align-content: start; } .cles b { font-size: 1.7rem; } .cles span { font-size: .88rem; color: var(--ink2); } thead th { background: var(--sunk); padding: 9px; } td i { display: inline-block; height: 9px; background: var(--bar); border-radius: 0 3px 3px 0; margin-right: 8px; }</style>
