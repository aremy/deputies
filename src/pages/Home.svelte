<script>
  import { app, G, scrutins, votesOf, load, byId } from '../lib/store.svelte.js'
  import { int, pc, day, month, big, POS } from '../lib/fmt.js'
  import { aide, label, M } from '../lib/metrics.js'
  import { tip } from '../ui/tip.svelte.js'
  import Info from '../ui/Info.svelte'
  import Hemi from '../ui/Hemi.svelte'
  import Gr from '../ui/Gr.svelte'
  import Dep from '../ui/Dep.svelte'
  import Line from '../ui/Line.svelte'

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
  const names = { typique: ['Scrutin typique', 'Un jour normal'], solennel: ['Dernier vote solennel', 'Quand il y a des caméras'], serre: ['Le plus serré', 'Ça se joue à rien'], dernier: ['Dernier scrutin', 'Le dernier'] }
  scrutins().then((s) => (sc = s))
  $effect(() => { const s = picks[view]; if (s) { cur = s; votesOf(s.n).then((v) => { if (cur === s) votes = v }) } })
  let seated = $derived(votes && cur ? app.deps.filter((x) => votes[x.id] > 0) : null)
  const C = { 2: 'var(--pour)', 3: 'var(--contre)', 4: 'var(--abst)' }
  const fill = (x) => { const v = votes?.[x.id]; return C[v] ? { c: C[v] } : { c: 'var(--hole)', h: true } }

  let gr = $state(null), infl = $state(null), res = $state(null)
  load('groupes').then((x) => (gr = x)); load('influence').then((x) => (infl = x)); load('reseau').then((x) => (res = x))
  const elig = app.deps.filter((x) => x.actif && x.nb >= 1000)
  const top = (k, dir = -1, n = 3, ok = (x) => true) => elig.filter((x) => x[k] != null && ok(x)).sort((a, b) => dir * (a[k] - b[k])).slice(0, n)
  const boards = [
    ['part', 1, (x) => !x.role], ['inter', -1], ['abst', -1], ['contra', -1], ['fix', -1], ['host', -1, (x) => x.mots > 10000], ['ndiss', -1], ['deleg', -1],
  ]
  let i = $derived(app.roast ? 1 : 0)
</script>

<section class="hero">
  <div class="txt">
    {#if app.roast}
      <h1>{cur ? `${577 - present(cur)} sièges à remplir` : 'Il y a quelqu’un ?'}</h1>
      <p class="lead">{#if cur}{view === 'typique' ? 'Voici un scrutin parfaitement ordinaire' : 'Ici'} : {int(present(cur))} votants pour 577 sièges. Les points vides, c'est vous qui les payez. En moyenne, un député participe à {pc(m.part)} des scrutins.{/if}</p>
    {:else}
      <h1>Ce que font vraiment vos députés</h1>
      <p class="lead">{int(m.scrutins)} scrutins, {int(m.amendements)} amendements et {big(m.mots)} de mots prononcés depuis juillet 2024, reliés aux déclarations d'intérêts. Chaque chiffre renvoie à sa source officielle.</p>
    {/if}
    <div class="seg" role="group" aria-label="Scrutin affiché">{#each Object.entries(names) as [k, n]}<button class={{ on: view === k }} aria-pressed={view === k} onclick={() => (view = k)}>{n[i]}</button>{/each}</div>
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
  <h2>{app.roast ? 'Au tableau' : 'À retenir'}</h2>
  <div class="facts">
    <a href="#/scrutins?serre=1"><b class="num">{int(m.serres)}</b><span>{app.roast ? 'scrutins joués à 3 voix près ou moins. La machine à café a peut-être fait la loi.' : 'scrutins décidés à trois voix près ou moins'}</span></a>
    <a href="#/groupes?a=LFI&b=RN"><b class="num">{pc(m.lfirn)}</b><span>{app.roast ? 'des votes où LFI et RN appuient sur le même bouton. Ne leur dites pas.' : 'des scrutins où LFI et RN ont pris la même position'}</span></a>
    <a href="#/palmares/fix"><b class="num">{int(m.fix)}</b><span>{app.roast ? 'fois où un député a juré après coup que son doigt avait glissé' : 'mises au point : des députés déclarent après coup avoir voulu voter autrement'}</span></a>
    <a href="#/palmares/contra"><b class="num">{int(m.contra)}</b><span>{app.roast ? 'fois où un député a voté contre un amendement qu’il avait signé' : 'votes contre un amendement portant sa propre signature'}</span></a>
    {#if infl}<a href="#/influence"><b class="num">{int(infl.nq)}</b><span>{app.roast ? 'questions écrites rendues en copie carbone par plusieurs députés' : 'séries de questions écrites quasi identiques déposées par plusieurs députés'}</span></a>{/if}
    <a href="#/debats"><b class="num">{int(m.interj)}</b><span>{app.roast ? 'cris, piques et « oh là là » consignés pour la postérité' : 'interjections consignées dans les comptes rendus de séance'}</span></a>
  </div>
</section>

<section class="sect">
  <h2>{app.roast ? 'Les nominés sont' : 'Classements'}</h2>
  <p>{app.roast ? 'Mêmes chiffres que dans la version sérieuse, avec moins de tact. Les congés maladie et maternité ne sont pas publiés : un mauvais score peut avoir une bonne raison.' : 'Députés en exercice ayant siégé pour au moins 1 000 scrutins. Les congés maladie et maternité ne sont pas publiés : un chiffre bas peut avoir une bonne raison.'}</p>
  <div class="boards">
    {#each boards as [k, dir, ok]}
      <article class="panel">
        <h3><a href="#/palmares/{k}" {@attach tip(aide(k))}>{label(k, app.roast)}</a> <Info {k} /></h3>
        <ol>{#each top(k, dir, 4, ok) as x}<li><Dep id={x.id} photo /><span class="num">{M[k].f(x[k])}</span></li>{/each}</ol>
        <p class="note">{M[k].d}{k === 'part' ? ' Hors présidences et passages au Gouvernement.' : ''}</p>
      </article>
    {/each}
  </div>
</section>

<section class="sect grid side">
  <div class="panel">
    <header><h2>{app.roast ? 'Le remplissage, mois par mois' : 'Participation aux scrutins'} <Info k="part" /></h2><p>Part des députés ayant pris part au vote, moyenne mensuelle.</p></header>
    <Line x={m.mois} fx={month} f={(v) => Math.round(v) + ' %'} series={[{ n: 'Participation', c: 'var(--bar)', v: m.partMois }]} h={210} />
    <p class="note">Une participation basse n'est pas forcément de la paresse : les groupes organisent des permanences et beaucoup de travail se fait hors de l'hémicycle. <a href="#/methode">Comment lire ces chiffres</a></p>
  </div>
  <div class="panel">
    <header><h2>{app.roast ? 'Duos inattendus' : 'Proximités entre groupes différents'} <Info a="surprise" /></h2><p>Paires qui votent ensemble bien plus que leurs groupes respectifs.</p></header>
    {#if res}<ul class="list">{#each res.surprise.slice(0, 5) as p}<li><div class="row"><div><Dep id={p.a} /><br /><Dep id={p.b} /></div><a class="num" href="#/duel/{p.a}/{p.b}">{pc(p.sim)}</a></div></li>{/each}</ul>{/if}
    <p class="note"><a href="#/liens">Tous les liens</a></p>
  </div>
</section>

<style>
  .hero { display: grid; grid-template-columns: minmax(280px, 5fr) minmax(0, 8fr); gap: 28px; align-items: center; padding: 30px 0 6px; --hl: var(--page-ink2); --hole: color-mix(in srgb, var(--page-ink) 30%, var(--bg)); }
  .txt { display: grid; gap: 16px; justify-items: start; }
  .res { font-size: .92rem; } .res ul { display: flex; flex-wrap: wrap; gap: 4px 14px; list-style: none; padding: 0; margin: 8px 0 0; } .res li { display: flex; align-items: center; gap: 6px; } .res i { width: 10px; height: 10px; border-radius: 50%; } .res i.o { border: 1.5px solid var(--hole); } .sm { color: var(--page-ink2); font-size: .87rem; }
  :global(.roast) .hemi { --pour: #5fd39a; --contre: #ff9d8a; --abst: #ffd84a; } :global(.roast) .res { --pour: #5fd39a; --contre: #ff9d8a; --abst: #ffd84a; }
  .facts { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); margin-top: 8px; column-gap: 30px; }
  .facts a { display: flex; gap: 14px; align-items: baseline; padding: 13px 0; border-top: 1px solid var(--page-line); text-decoration: none; } .facts b { font-size: 1.6rem; color: var(--page-link); min-width: 5.3rem; } .facts span { color: var(--page-ink2); font-size: .92rem; } .facts a:hover span { color: var(--page-ink); text-decoration: underline; }
  .boards { display: grid; grid-template-columns: repeat(auto-fill, minmax(298px, 1fr)); gap: 14px; } .boards .panel { padding: 16px 18px; display: grid; align-content: start; gap: 8px; } .boards h3 a { text-decoration: none; } .boards h3 a:hover { text-decoration: underline; }
  ol { list-style: none; padding: 0; margin: 0; } ol li { display: flex; justify-content: space-between; align-items: center; gap: 8px; padding: 4px 0; font-size: .9rem; } .boards .note { font-size: .79rem; line-height: 1.4; }
  @media (max-width: 900px) { .facts { grid-template-columns: minmax(0, 1fr); } .hero { grid-template-columns: minmax(0, 1fr); gap: 14px; padding-top: 22px; } }
</style>
