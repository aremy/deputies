<script>
  import { int, pc, month } from '../../lib/fmt.js'
  import { G } from '../../lib/store.svelte.js'
  import { lire, ORDRE } from '../senat.svelte.js'
  import { vivier, classer, I, aide } from '../indic.js'
  import Line from '../../ui/Line.svelte'
  import Bars from '../../ui/Bars.svelte'
  import Info from '../../ui/Info.svelte'
  import Sen from '../Sen.svelte'
  import Pile from '../Pile.svelte'
  let d = $state.raw(null), t = $state.raw([]); lire('debats').then((x) => (d = x)); lire('textes').then((x) => (t = x))
  let tot = $derived(d ? d.mois.map((_, i) => ORDRE.reduce((a, g) => a + d.parmois[g][i], 0)) : []), gr = $state.raw([])
  lire('groupes').then((x) => (gr = x.groupes))
  const pool = vivier(), cl = classer(pool, 'intr')
</script>
<div class="head"><h1>Débats au Sénat</h1><p class="lead">Qui prend la parole en séance, et sur quoi. Le Sénat publie le nombre d'interventions, pas leur durée : une phrase compte autant qu'un discours.</p></div>
{#if d}
<div class="grid g2">
  <div class="panel"><header><h2>Prises de parole par mois</h2><p>Sénateurs seulement, hors présidence de séance. Les creux sont les mois sans session.</p></header><Line x={d.mois} fx={month} f={int} series={[{ n: 'Interventions', c: 'var(--bar)', v: tot }]} h={230} /></div>
  <div class="panel"><header><h2>Par groupe, à taille égale <Info c={{ t: 'Prises de parole par groupe', l: ['Médiane de ses membres ayant au moins un an de mandat : la moitié intervient plus, l’autre moitié moins.'], w: 'Compare la place prise dans le débat sans avantager les grands groupes. Les petits groupes ont un temps garanti, réparti entre moins d’orateurs.' }} /></h2><p>Interventions par mois de mandat, pour le sénateur médian du groupe.</p></header><Bars rows={gr.filter((r) => r.g !== 'NI').map((r) => ({ g: r.g, v: r.intr, c: G[r.g].c })).sort((a, b) => b.v - a.v)} f={I.intr.f} lab="74px" /></div>
  <div class="panel"><header><h2>À quel moment</h2><p>L'examen des textes représente {pc((100 * d.genres[0][1]) / d.n)} des interventions. Le reste :</p></header><Pile rows={d.genres.slice(1).map(([k, n, g]) => ({ k, n, g }))} lab="150px" /></div>
  <div class="panel"><header><h2>Prennent le plus la parole <Info c={aide('intr')} /></h2><p>Par mois de mandat. Les rapporteurs sont avantagés : ils s'expriment sur chaque amendement.</p></header><ul class="list">{#each cl.slice(0, 10) as r}<li class="row"><Sen id={r.id} /><span class="num">{I.intr.f(r.v)}</span></li>{/each}</ul><p class="note"><a href="#/senat/palmares/intr">Classement complet</a></p></div>
</div>
<section class="sect"><h2>Textes les plus débattus</h2><div class="panel"><Bars rows={t.toSorted((a, b) => b.int - a.int).slice(0, 15).map((x) => ({ k: x.t, h: `#/senat/texte/${x.id}`, v: x.int }))} f={int} lab="min(46%, 380px)" /></div></section>
{/if}
