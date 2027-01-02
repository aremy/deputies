<script>
  import { app, G } from '../../lib/store.svelte.js'
  import { int, pc, dec, month } from '../../lib/fmt.js'
  import { S, lire, VRAIS } from '../senat.svelte.js'
  import { I, A, aide, SORTS } from '../indic.js'
  import Matrix from '../../ui/Matrix.svelte'
  import Line from '../../ui/Line.svelte'
  import Bars from '../../ui/Bars.svelte'
  import Gr from '../../ui/Gr.svelte'
  import Mot from '../../ui/Mot.svelte'
  import Info from '../../ui/Info.svelte'
  let d = $state.raw(null); lire('groupes').then((x) => (d = x))
  let g = $derived(VRAIS.includes(app.route.parts[2]) ? app.route.parts[2] : null), me = $derived(d?.groupes.find((x) => x.g === g))
  const acc = (a, b) => d.accords[`${a}|${b}`] ?? d.accords[`${b}|${a}`] ?? [null, 0]
  const med = (k) => ({ ...aide(k), l: [I[k].d, 'Pour un groupe : médiane de ses membres ayant au moins un an de mandat.'] })
  const cols = [['membres', 'Membres', int, A.membres], ['femmes', 'Femmes', pc, A.femmes], ['age', 'Âge médian', int, aide('age')], ['com', 'Commission', pc, med('com')], ['gr', 'Grands rendez-vous', pc, med('gr')], ['sea', 'Séance', pc, med('sea')], ['coh', 'Cohésion', pc, A.coh], ['gagne', 'Votes gagnants', pc, A.gagne], ['amdr', 'Amendements par mois', dec, med('amdr')], ['amdtx', 'Taux d’adoption', pc, { ...aide('amdtx'), l: ['Adoptés rapportés aux amendements adoptés ou rejetés, tous ceux du groupe réunis.'] }], ['intr', 'Prises de parole par mois', dec, med('intr')]]
  let membres = $derived(S.sen.filter((x) => x.actif && x.g === g).sort((a, b) => a.nom.localeCompare(b.nom, 'fr')))
</script>
{#if d && !g}
<div class="head"><h1>Groupes politiques du Sénat</h1><p class="lead">Qui vote avec qui, qui gagne et qui est présent. La majorité du Sénat n'est pas celle de l'Assemblée.</p></div>
<div class="panel"><header><h2>Accord entre groupes <Info c={A.accord} /></h2><p>Part des scrutins où les positions majoritaires coïncident. Le groupe UNT n'existe que depuis octobre 2026.</p></header>
  <Matrix groups={VRAIS} v={(a, b) => acc(a, b)[0]} f={(x) => Math.round(x)} lo={0} hi={100} diag={false} rowLabel="% d'accord" t={(a, b) => ({ t: `${a} et ${b}`, l: [`${pc(acc(a, b)[0])} d'accord`, `${int(acc(a, b)[1])} scrutins comparés`] })} /></div>
<section class="sect"><h2>Tableau comparatif</h2><div class="panel flat"><div class="scroll"><table><thead><tr><th>Groupe</th>{#each cols as [, l, , c]}<th class="r"><Mot {c}>{l}</Mot></th>{/each}</tr></thead>
  <tbody>{#each d.groupes as r}<tr><td><Gr g={r.g} link={r.g !== 'NI'} /></td>{#each cols as [k, , f]}<td class="r">{r[k] == null ? '' : f(r[k])}</td>{/each}</tr>{/each}</tbody></table></div></div></section>
{:else if d}
<div class="head"><p><a href="#/senat/groupes">Tous les groupes du Sénat</a></p><h1>{me.n}</h1><p class="lead">{me.membres} membres, {pc(me.femmes)} de femmes, {dec(me.age)} ans d'âge médian.{me.ndis < me.membres / 2 ? ` Seuls ${me.ndis} ont plus d'un an de mandat depuis octobre 2023 : les médianes sont fragiles.` : ''}</p></div>
<div class="panel cles">{#each cols.slice(3) as [k, l, f, c]}<div><span>{l} <Info {c} /></span><b class="num">{f(me[k])}</b></div>{/each}</div>
<div class="grid g2" style="margin-top:16px">
  <div class="panel"><header><h3>Cohésion par mois <Info c={A.coh} /></h3></header><Line x={d.mois} fx={month} f={(v) => Math.round(v) + ' %'} min={50} max={100} series={[{ n: 'Cohésion', c: G[g].c, v: me.cohm }]} /></div>
  <div class="panel"><header><h3>Accord avec les autres groupes <Info c={A.accord} /></h3></header><Bars rows={VRAIS.filter((q) => q !== g).map((q) => ({ g: q, v: acc(g, q)[0], c: G[q].c, t: { t: `${g} et ${q}`, l: [`${int(acc(g, q)[1])} scrutins comparés`] } })).sort((a, b) => b.v - a.v)} f={pc} max={100} lab="74px" /></div>
  <div class="panel"><header><h3>Sort de ses amendements <Info c={A.sorts} /></h3></header><Bars rows={SORTS.map((k, i) => ({ k, v: me.sorts[i] })).filter((r) => r.v)} f={int} lab="130px" /></div>
  <div class="panel"><header><h3>Ses membres</h3></header><ul class="mb">{#each membres as x (x.id)}<li><a href="#/senat/senateur/{x.id}">{x.n}</a> <span class="mut">{x.dep}</span></li>{/each}</ul><p class="note"><a href="#/senat/senateurs?g={g}">Comparer leurs chiffres</a>, ou <a href="#/senat/palmares?g={g}">leurs classements</a></p></div>
</div>
{/if}
<style>.cles { display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 14px; } .cles div { display: grid; } .cles span { font-size: .85rem; color: var(--ink2); } .cles b { font-size: 1.5rem; } .mb { list-style: none; margin: 0 0 10px; padding: 0; columns: 230px; font-size: .9rem; max-height: 420px; overflow: auto; } .mb li { padding: 3px 0; break-inside: avoid; } thead th { background: var(--sunk); padding: 9px; }</style>
