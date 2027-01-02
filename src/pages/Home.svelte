<script>
  import { app, G, scrutins, votesOf, load, byId } from '../lib/store.svelte.js'
  import { int, pc, day, month, big, POS } from '../lib/fmt.js'
  import { vivier, extremes } from '../lib/classements.js'
  import Carte from '../ui/Carte.svelte'
  import Info from '../ui/Info.svelte'
  import Hemi from '../ui/Hemi.svelte'
  import Gr from '../ui/Gr.svelte'
  import Dep from '../ui/Dep.svelte'
  import Line from '../ui/Line.svelte'
  import { comptes, CAISSES, md } from '../lib/budget.js'

  const m = app.meta
  let sc = $state(null), votes = $state(null), cur = $state(null), view = $state('typique')
  const present = (s) => s.p + s.c + s.a
  let picks = $derived.by(() => {
    if (!sc) return {}
    const l = sc.list.filter((s) => s.k !== 'censure').slice(-3000)
    const sorted = l.slice().sort((a, b) => present(a) - present(b))
    const med = sorted[sorted.length >> 1]
    const sol = sc.list.findLast((s) => s.ty === 'SPS')
    const serre = l.filter((s) => s.p + s.c > 150).reduce((a, b) => (Math.abs(b.p - b.c) <= Math.abs(a.p - a.c) ? b : a))
    return { typique: med, solennel: sol, serre, dernier: sc.list.at(-1) }
  })
  const names = { typique: 'Scrutin typique', solennel: 'Dernier vote solennel', serre: 'Le plus serré', dernier: 'Dernier scrutin' }
  scrutins().then((s) => (sc = s))
  $effect(() => { const s = picks[view]; if (s) { cur = s; votesOf(s.n).then((v) => { if (cur === s) votes = v }) } })
  let seated = $derived(votes && cur ? app.deps.filter((x) => votes[x.id] > 0) : null)
  const C = { 2: 'var(--pour)', 3: 'var(--contre)', 4: 'var(--abst)' }
  const fill = (x) => { const v = votes?.[x.id]; return C[v] ? { c: C[v] } : { c: 'var(--hole)', h: true } }

  let gr = $state(null), infl = $state(null), res = $state(null)
  load('groupes').then((x) => (gr = x)); load('influence').then((x) => (infl = x)); load('reseau').then((x) => (res = x))
  const pool = vivier()
  let pub = $state.raw(null), senat = $state.raw(null)
  load('meta', 'senat').then((x) => (senat = x)).catch(() => {})
  comptes().then((x) => (pub = x)).catch(() => {})
</script>

<section class="hero">
  <div class="txt">
      <h1>Ce que font vraiment vos députés</h1>
      <p class="lead">{int(m.scrutins)} scrutins, {int(m.amendements)} amendements et {big(m.mots)} de mots prononcés depuis juillet 2024, reliés aux déclarations d'intérêts. Chaque chiffre renvoie à sa source officielle.</p>
    <div class="seg" role="group" aria-label="Scrutin affiché">{#each Object.entries(names) as [k, n]}<button class={{ on: view === k }} aria-pressed={view === k} onclick={() => (view = k)}>{n}</button>{/each}</div>
    {#if cur}
      <div class="res">
        <p><a href="#/scrutin/{cur.n}">{cur.t}</a></p>
        <p class="sm">{cur.texte ? cur.texte + ', ' : ''}{day(cur.d)}</p>
        <ul><li><i style="background:var(--pour)"></i>{cur.p} pour</li><li><i style="background:var(--contre)"></i>{cur.c} contre</li><li><i style="background:var(--abst)"></i>{cur.a} abst.</li><li><i class="o"></i>{int(577 - present(cur))} sans vote</li></ul>
      </div>
    {/if}
  </div>
  <div class="hemi"><Hemi {fill} list={seated} info={(x) => [`${POS[votes?.[x.id]] ?? ''} sur ce scrutin`, `Participation générale : ${pc(x.part)}`]} label="Votes de chaque député sur le scrutin affiché" /></div>
</section>

<section class="sect" style="margin-top:30px">
  <h2>À retenir</h2>
  <div class="facts">
    <a href="#/scrutins?serre=1"><b class="num">{int(m.serres)}</b><span>scrutins décidés à trois voix près ou moins</span></a>
    {#if gr}{const e = $derived(extremes(gr))}<a href="#/groupes?a={e.proches.a}&b={e.proches.b}"><b class="num">{pc(e.proches.v)}</b><span>de votes identiques entre {e.proches.a} et {e.proches.b}, les deux groupes les plus proches. Les plus éloignés, {e.loin.a} et {e.loin.b} : {pc(e.loin.v)}</span></a>{/if}
    <a href="#/palmares/fix"><b class="num">{int(m.fix)}</b><span>mises au point : des députés déclarent après coup avoir voulu voter autrement</span></a>
    <a href="#/palmares/contra"><b class="num">{int(m.contra)}</b><span>votes contre un amendement portant sa propre signature</span></a>
    {#if infl}<a href="#/influence"><b class="num">{int(infl.nq)}</b><span>séries de questions écrites quasi identiques déposées par plusieurs députés</span></a>{/if}
    <a href="#/debats"><b class="num">{int(m.interj)}</b><span>interjections consignées dans les comptes rendus de séance</span></a>
  </div>
</section>

<section class="sect">
  <a class="argent" href="#/senat">
    <div><h2>Et au Sénat ?</h2><p>{senat ? `${int(senat.scrutins)} scrutins, ${int(senat.amendements)} amendements` : 'Scrutins, amendements'} et les présences relevées : le même suivi pour les 348 sénateurs.</p></div>
    {#if senat}<div class="barre" aria-hidden="true">{#each senat.taille as [g, n, c]}<span style="flex:{n}"><i style="background:{c}"></i>{n > 30 ? g : ''}</span>{/each}</div>{/if}
  </a>
</section>

{#if pub}
<section class="sect" style="margin-top:0">
  <a class="argent" href="#/budget">
    <div><h2>Et l'argent public ?</h2><p>{md(pub.dep[pub.i])} dépensés en {pub.an}. Suivez chaque impôt jusqu'à son usage, des retraites aux prisons.</p></div>
    <div class="barre" aria-hidden="true">{#each pub.flux.K as k (k)}<span style="flex:{pub.flux.F.reduce((a, f) => a + pub.depenses[f].c[k], 0)}"><i style="background:{CAISSES[k].c}"></i>{CAISSES[k].n}</span>{/each}</div>
  </a>
</section>
{/if}

<section class="sect">
  <h2>Classements</h2>
  <p>Députés en exercice ayant siégé pour au moins 1 000 scrutins, hors présidences et anciens ministres. Les congés maladie et maternité ne sont pas publiés : un mauvais rang peut avoir une bonne raison.</p>
  <div class="cq"><div class="cartes">{#each ['part', 'com', 'absownp', 'contra', 'amdok'] as k}<Carte {k} {pool} />{/each}</div></div>
  <p style="margin-top:14px"><a href="#/palmares">Tous les classements, députés et groupes</a>, ou <a href="#/cartes/part">les mêmes chiffres sur la carte de France</a>. Pas familier de l'Assemblée ? <a href="#/comprendre">Comprendre ce que mesurent ces chiffres</a></p>
</section>

<section class="sect grid side">
  <div class="panel">
    <header><h2>Participation aux scrutins <Info k="part" /></h2><p>Part des députés ayant pris part au vote, moyenne mensuelle.</p></header>
    <Line x={m.mois} fx={month} f={(v) => Math.round(v) + ' %'} series={[{ n: 'Participation', c: 'var(--bar)', v: m.partMois }]} h={210} />
    <p class="note">Une participation basse n'est pas forcément de la paresse : les groupes organisent des permanences et beaucoup de travail se fait hors de l'hémicycle. <a href="#/methode">Comment lire ces chiffres</a></p>
  </div>
  <div class="panel">
    <header><h2>Proximités entre groupes différents <Info a="surprise" /></h2><p>Paires qui votent ensemble bien plus que leurs groupes respectifs.</p></header>
    {#if res}<ul class="list">{#each res.surprise.slice(0, 5) as p}<li><div class="row"><div><Dep id={p.a} /><br /><Dep id={p.b} /></div><a class="num" href="#/duel/{p.a}/{p.b}">{pc(p.sim)}</a></div></li>{/each}</ul>{/if}
    <p class="note"><a href="#/liens">Tous les liens</a></p>
  </div>
</section>

<style>
  .hero { display: grid; grid-template-columns: minmax(280px, 5fr) minmax(0, 8fr); gap: 28px; align-items: center; padding: 30px 0 6px; --hl: var(--page-ink2); --hole: color-mix(in srgb, var(--page-ink) 30%, var(--bg)); }
  .txt { display: grid; gap: 16px; justify-items: start; }
  .res { font-size: .92rem; } .res ul { display: flex; flex-wrap: wrap; gap: 4px 14px; list-style: none; padding: 0; margin: 8px 0 0; } .res li { display: flex; align-items: center; gap: 6px; } .res i { width: 10px; height: 10px; border-radius: 50%; } .res i.o { border: 1.5px solid var(--hole); } .sm { color: var(--page-ink2); font-size: .87rem; }
  .facts { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); margin-top: 8px; column-gap: 30px; }
  .facts a { display: flex; gap: 14px; align-items: baseline; padding: 13px 0; border-top: 1px solid var(--page-line); text-decoration: none; } .facts b { font-size: 1.6rem; color: var(--page-link); min-width: 5.3rem; } .facts span { color: var(--page-ink2); font-size: .92rem; } .facts a:hover span { color: var(--page-ink); text-decoration: underline; }
  .argent { display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1.2fr); gap: 14px 36px; align-items: center; padding: 18px 0; border-block: 1px solid var(--page-line); text-decoration: none; } .sect + .sect > .argent { border-top: 0; } .argent:hover h2 { text-decoration: underline; text-decoration-thickness: 2px; text-underline-offset: 4px; } .argent h2 { margin-bottom: 4px; } .argent p { color: var(--page-ink2); }
  .barre { display: flex; gap: 2px; font-size: .82rem; color: var(--page-ink2); } .barre span { min-width: 0; } .barre i { display: block; height: 14px; margin-bottom: 5px; } .barre span:last-child i { border-radius: 0 4px 4px 0; }
  @media (max-width: 900px) { .argent { grid-template-columns: minmax(0, 1fr); } .facts { grid-template-columns: minmax(0, 1fr); } .hero { grid-template-columns: minmax(0, 1fr); gap: 14px; padding-top: 22px; } }
</style>
