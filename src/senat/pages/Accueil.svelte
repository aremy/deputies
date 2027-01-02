<script>
  import { int, pc, day, month } from '../../lib/fmt.js'
  import { lire, S, ORDRE, scrutins, votesDe, POS, COUL } from '../senat.svelte.js'
  import { vivier, aide } from '../indic.js'
  import Hemi from '../../ui/Hemi.svelte'
  import Line from '../../ui/Line.svelte'
  import Info from '../../ui/Info.svelte'
  import Rang from '../Rang.svelte'
  import Sen from '../Sen.svelte'
  const m = S.meta, pool = vivier(), sieges = S.sen.filter((x) => x.actif)
  let sc = $state.raw(null), votes = $state.raw(null), cur = $state.raw(null), vue = $state('dernier'), gr = $state.raw(null)
  scrutins().then((s) => (sc = s)); lire('groupes').then((d) => (gr = d))
  let choix = $derived.by(() => {
    if (!sc) return {}
    const l = sc.list
    const serre = l.filter((s) => s.p + s.c > 200).reduce((a, b) => (Math.abs(b.p - b.c) <= Math.abs(a.p - a.c) ? b : a))
    return { dernier: l.at(-1), ensemble: l.findLast((s) => s.k === 'ensemble'), serre, divise: l.reduce((a, b) => (b.ndiss >= a.ndiss ? b : a)) }
  })
  const noms = { dernier: 'Dernier scrutin', ensemble: 'Dernier vote sur un texte', serre: 'Le plus serré', divise: 'Le plus divisé' }
  $effect(() => { const s = choix[vue]; if (s) { cur = s; votesDe(s.id).then((v) => { if (cur === s) votes = v }) } })
  let assis = $derived(votes ? S.sen.filter((x) => votes[x.id]) : sieges)
  const fill = (x) => (COUL[votes?.[x.id]] ? { c: COUL[votes[x.id]] } : { c: 'var(--hole)', h: true })
  let paires = $derived(gr ? Object.entries(gr.accords).filter(([, [, n]]) => n > 100).sort((a, b) => b[1][0] - a[1][0]) : [])
  const duo = (p) => p[0].replace('|', ' et ')
</script>
<section class="hero">
  <div class="txt">
    <h1>Ce que font vraiment vos sénateurs</h1>
    <p class="lead">{int(m.scrutins)} scrutins, {int(m.amendements)} amendements et {int(m.interventions)} prises de parole depuis octobre 2023, avec les présences relevées par le Sénat.</p>
    <div class="seg" role="group" aria-label="Scrutin affiché">{#each Object.entries(noms) as [k, n]}<button class={{ on: vue === k }} aria-pressed={vue === k} onclick={() => (vue = k)}>{n}</button>{/each}</div>
    {#if cur}<div class="res"><p><a href="#/senat/scrutin/{cur.id}">{cur.t}</a></p><p class="sm">{day(cur.d)}, {cur.ok ? 'adopté' : 'rejeté'}</p>
      <ul><li><i style="background:var(--pour)"></i>{cur.p} pour</li><li><i style="background:var(--contre)"></i>{cur.c} contre</li><li><i style="background:var(--abst)"></i>{cur.a} abst.</li><li><i class="o"></i>{assis.length - cur.p - cur.c - cur.a} sans vote</li></ul></div>{/if}
  </div>
  <div class="hemi"><Hemi {fill} list={assis} ordre={ORDRE} rangs={9} lien="#/senat/senateur/" info={(x) => [`${POS[votes?.[x.id]] ?? ''} sur ce scrutin`, `Présence en commission : ${pc(x.com)}`]} label="Vote de chaque sénateur sur le scrutin affiché" /></div>
</section>
<p class="sm" style="max-width:none">Au Sénat, un seul collègue dépose en général les bulletins de tout son groupe : voir beaucoup de votes ne veut pas dire que l'hémicycle est plein. <a href="#/senat/comprendre">Comprendre le Sénat</a></p>

<section class="sect" style="margin-top:30px">
  <h2>À retenir</h2>
  <div class="facts">
    {#if paires.length}<a href="#/senat/groupes"><b class="num">{pc(paires[0][1][0])}</b><span>de positions identiques entre {duo(paires[0])}, les deux groupes les plus proches. Les plus éloignés, {duo(paires.at(-1))} : {pc(paires.at(-1)[1][0])}</span></a>{/if}
    <a href="#/senat/questions"><b class="num">{pc(m.qe[1])}</b><span>des questions écrites ont reçu une réponse, et {pc(m.qe[2])} dans les deux mois prévus par le règlement</span></a>
    <a href="#/senat/textes?or=S&fam=ppl"><b class="num">{pc((100 * m.pplsenat[0]) / m.pplsenat[1])}</b><span>des propositions de loi examinées d'abord au Sénat sont devenues des lois, soit {m.pplsenat[0]} sur {m.pplsenat[1]}</span></a>
    <a href="#/senat/scrutins?serre=1"><b class="num">{int(m.serres)}</b><span>scrutins décidés à dix voix près ou moins</span></a>
    <a href="#/senat/palmares/fix"><b class="num">{int(m.fix)}</b><span>mises au point inscrites au compte rendu après un vote</span></a>
    <a href="#/senat/influence"><b class="num">{int(m.ncopies)}</b><span>séries d'amendements quasi identiques signées par des groupes différents</span></a>
  </div>
</section>
<section class="sect">
  <h2>Classements</h2>
  <p>Sénateurs en exercice ayant siégé au moins un an depuis octobre 2023, hors présidences et anciens ministres. Les congés maladie et maternité ne sont pas publiés : un mauvais rang peut avoir une bonne raison.</p>
  <div class="cq"><div class="cartes">{#each ['com', 'gr', 'loy', 'fix', 'amdok', 'rap', 'qag'] as k}<Rang {k} {pool} />{/each}</div></div>
  <p style="margin-top:14px"><a href="#/senat/palmares">Tous les classements</a>, ou <a href="#/senat/cartes/com">les mêmes chiffres sur la carte de France</a>.</p>
</section>
<section class="sect grid side">
  <div class="panel"><header><h2>Présence en séance <Info c={aide('sea')} /></h2><p>Part des sénateurs relevés présents à l'examen des textes et aux débats, par mois.</p></header>
    <Line x={m.presence.mois} fx={month} f={(v) => Math.round(v) + ' %'} series={[{ n: 'Présence', c: 'var(--bar)', v: m.presence.sea }]} h={210} /></div>
  <div class="panel"><header><h2>Ils travaillent ensemble</h2><p>Sénateurs de groupes différents qui signent le plus d'amendements en commun.</p></header>
    {#if gr}<ul class="list">{#each gr.liens.slice(0, 5) as [a, b, n]}<li class="row"><div><Sen id={a} /><br /><Sen id={b} /></div><span class="num">{int(n)}</span></li>{/each}</ul>{/if}<p class="note"><a href="#/senat/liens">Tous les liens</a></p></div>
</section>
<style>
  .hero { display: grid; grid-template-columns: minmax(280px, 5fr) minmax(0, 8fr); gap: 28px; align-items: center; padding: 30px 0 14px; --hl: var(--page-ink2); --hole: color-mix(in srgb, var(--page-ink) 30%, var(--bg)); }
  .txt { display: grid; gap: 16px; justify-items: start; } .res { font-size: .92rem; } .res ul { display: flex; flex-wrap: wrap; gap: 4px 14px; list-style: none; padding: 0; margin: 8px 0 0; } .res li { display: flex; align-items: center; gap: 6px; } .res i { width: 10px; height: 10px; border-radius: 50%; } .res i.o { border: 1.5px solid var(--hole); } .sm { color: var(--page-ink2); font-size: .87rem; }
  .facts { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); margin-top: 8px; column-gap: 30px; } .facts a { display: flex; gap: 14px; align-items: baseline; padding: 13px 0; border-top: 1px solid var(--page-line); text-decoration: none; } .facts b { font-size: 1.6rem; color: var(--page-link); min-width: 5.3rem; } .facts span { color: var(--page-ink2); font-size: .92rem; } .facts a:hover span { color: var(--page-ink); text-decoration: underline; }
  @media (max-width: 900px) { .facts { grid-template-columns: minmax(0, 1fr); } .hero { grid-template-columns: minmax(0, 1fr); gap: 14px; padding-top: 22px; } }
</style>
