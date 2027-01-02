<script>
  import { int, pc } from '../../lib/fmt.js'
  import { lire, VRAIS, sid, ORDRE } from '../senat.svelte.js'
  import { A } from '../indic.js'
  import Matrix from '../../ui/Matrix.svelte'
  import Info from '../../ui/Info.svelte'
  import Mot from '../../ui/Mot.svelte'
  import Sen from '../Sen.svelte'
  import { G } from '../../lib/store.svelte.js'
  let d = $state.raw(null), g = $state(''), part = $state(false); lire('groupes').then((x) => (d = x))
  let l = $derived(d ? d.liens.filter(([a, b]) => !g || sid[a].g === g || sid[b].g === g).toSorted((a, b) => (part ? b[3] - a[3] : b[2] - a[2])) : [])
</script>
<div class="head"><h1>Liens entre sénateurs</h1><p class="lead">Au Sénat, presque tout le monde vote comme son groupe : comparer les votes de deux sénateurs n'apprend rien. Les signatures communes, elles, sont un choix personnel.</p></div>
{#if d}
<div class="panel"><header><h2>Quels groupes signent ensemble ? <Info c={A.croise} /></h2><p>Lecture : {pc(d.croise['LR|UC'])} des amendements du groupe LR portent aussi la signature d'un membre du groupe UC.</p></header>
  <Matrix groups={VRAIS} v={(a, b) => d.croise[`${a}|${b}`] ?? 0} f={(x) => (x < .5 ? '' : Math.round(x))} lo={0} diag={false} rowLabel="% cosignés" t={(a, b, x) => ({ t: `${a} avec ${b}`, l: [`${pc(x)} des amendements du groupe ${a} sont signés aussi par un membre du groupe ${b}`] })} /></div>
<section class="sect"><h2>Duos par-delà les groupes</h2><p>Les 60 paires de sénateurs de groupes différents qui ont le plus d'amendements en commun.</p>
  <div class="controls"><select bind:value={g} aria-label="Groupe"><option value="">Tous les groupes</option>{#each ORDRE as q}<option value={q}>{G[q].n}</option>{/each}</select><label><input type="checkbox" bind:checked={part} /> Trier par part de leurs amendements</label></div>
  <div class="panel flat"><div class="scroll"><table><thead><tr><th>Sénateur</th><th>Sénateur</th><th class="r"><Mot c={A.paires}>Signatures communes</Mot></th><th class="r"><Mot c={A.paires}>Part</Mot></th></tr></thead><tbody>{#each l as [a, b, n, p] (a + b)}<tr><td><Sen id={a} /></td><td><Sen id={b} /></td><td class="r num">{int(n)}</td><td class="r">{pc(p)}</td></tr>{:else}<tr><td colspan="4" class="mut">Aucune paire de ce groupe parmi les 60 premières.</td></tr>{/each}</tbody></table></div></div></section>
{/if}
<style>thead th { background: var(--sunk); padding: 9px; }</style>
