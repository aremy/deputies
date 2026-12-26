<script>
  import { app, byId, load, scrutins, setQuery } from '../lib/store.svelte.js'
  import { int, pc, day } from '../lib/fmt.js'
  import { M } from '../lib/metrics.js'
  import { extremes } from '../lib/classements.js'
  import { ABSURDES, VARS, VERDICTS, analyser, force } from '../lib/correlations.js'
  import Info from '../ui/Info.svelte'
  import Nuage from '../ui/Nuage.svelte'

  const deps = app.deps, m = app.meta
  let gr = $state(null), infl = $state(null), res = $state(null), deb = $state(null), sc = $state(null)
  load('groupes').then((x) => (gr = x)); load('influence').then((x) => (infl = x)); load('reseau').then((x) => (res = x)); load('debats').then((x) => (deb = x)); scrutins().then((x) => (sc = x.list))
  let q = $derived(app.route.q), nom = (u) => byId[u]?.n ?? 'un ancien député'

  // 1. Phénomènes : tout est calculé, le texte suit les chiffres.
  let faits = $derived.by(() => {
    const o = [], max = (k) => deps.reduce((a, x) => (x[k] > a[k] ? x : a))
    if (sc) {
      const v = (s) => s.p + s.c + s.a, s = sc.filter((s) => s.k !== 'censure').reduce((a, z) => (v(z) < v(a) ? z : a))
      o.push(['Gênant', `${v(s)} votants`, 'Le scrutin le plus désert', `Le ${day(s.d)}, ${v(s)} députés sur 577 ont voté : ${s.p} pour, ${s.c} contre, ${s.a} abstention${s.a > 1 ? 's' : ''}. ${s.texte ? `Texte : ${s.texte}.` : ''}`, 'C’est parfaitement valable : le quorum n’est vérifié que si un président de groupe le demande.', `#/scrutin/${s.n}`, 'Voir le scrutin'])
    }
    if (deb) {
      const u = [...new Map(deb.vides.map((z) => [z[0], z[3]])).entries()], bas = u.filter((z) => z[1] < m.med.part).sort((a, z) => a[1] - z[1])
      if (bas.length) o.push(['Gênant', `${bas.length} sur ${u.length}`, 'Ils dénoncent les bancs vides… de loin', `${u.length} députés ont été relevés en train de pointer l’absence des autres. ${bas.length} participent eux-mêmes moins que la médiane (${pc(m.med.part)}). Le plus discret : ${nom(bas[0][0])}, ${pc(bas[0][1])}.`, 'On peut être absent des votes et présent le jour où l’on fait la remarque.', '#/debats', 'Lire les citations'])
    }
    const own = deps.reduce((t, x) => t + x.own, 0), abs = deps.reduce((t, x) => t + x.absown, 0)
    o.push(['Gênant', pc((100 * abs) / own), 'Des amendements orphelins de leur auteur', `Sur ${int(own)} votes portant sur un amendement identifié, son premier signataire était absent ${int(abs)} fois.`, 'Un collègue le défend souvent à sa place, et un même député peut avoir une commission au même moment.', '#/palmares/absownp', 'Voir le classement'])
    const c = max('contra'); o.push(['Gênant', int(m.contra), 'Signé, puis voté contre', `Autant de fois où un député a voté contre un amendement qui portait sa signature. Record : ${c.n}, ${c.contra} fois.`, 'L’amendement a parfois été réécrit entre la signature et le vote. Parfois.', '#/palmares/contra', 'Voir le classement'])
    const f = max('fix'); o.push(['Rigolo', int(m.fix), '« Je voulais voter l’inverse »', `Mises au point déposées après un vote. Record : ${f.n}, avec ${f.fix} rectifications. Le résultat, lui, ne bouge pas.`, 'Erreur de bouton ou remords : le compte rendu ne tranche pas.', '#/palmares/fix', 'Voir le classement'])
    if (infl) { const z = infl.questions[0]; o.push(['Rigolo', `${z.n} copies`, 'La même question, recopiée', `${z.a} députés de ${z.g.length} groupes ont envoyé presque mot pour mot la même question : « ${z.t} ». Au total, ${int(infl.nq)} séries de ce genre.`, 'Une organisation fournit souvent le modèle. C’est courant et légal.', '#/influence', 'Voir les séries']) }
    if (res) { const [u, w, n] = res.duels[0]; o.push(['Rigolo', int(n), 'Le vieux couple de l’hémicycle', `C’est le nombre de fois où ${nom(u)} (${byId[u]?.g}) a interpellé ${nom(w)} (${byId[w]?.g}) sans micro.`, 'Celui qui parle le plus se fait interrompre le plus : présider ou rapporter un texte expose.', '#/liens?vue=duels', 'Voir les duels']) }
    if (gr) { const e = extremes(gr); o.push(['Rigolo', pc(e.loin.v), 'Même les plus opposés votent parfois pareil', `${e.loin.a} et ${e.loin.b} sont les deux groupes les moins souvent d’accord : ils prennent quand même la même position dans ${pc(e.loin.v)} des scrutins. À l’autre bout, ${e.proches.a} et ${e.proches.b} : ${pc(e.proches.v)}.`, 'On compare la position majoritaire de chaque groupe, scrutin par scrutin. Voter pareil ne dit rien des raisons.', `#/groupes?a=${e.loin.a}&b=${e.loin.b}`, 'Comparer les groupes']) }
    if (gr) { const z = gr.groupes.filter((x) => x.g !== 'NI').reduce((a, x) => (x.rate > a.rate ? x : a)); o.push(['Trompeur', int(z.rate), 'Des victoires restées à la maison', `Scrutins que ${z.n} aurait gagnés si tous ses absents étaient venus voter comme leur groupe. Record de l’Assemblée.`, 'Les autres groupes ont aussi des absents, et un grand groupe en a forcément plus. Si tout le monde venait, la plupart de ces résultats ne changeraient pas.', `#/groupes/${z.g}`, 'Voir le groupe']) }
    const mu = deps.filter((x) => x.actif && x.nb >= 1000 && x.mots === 0)
    if (mu.length) o.push(['Trompeur', `${mu.length} député${mu.length > 1 ? 's' : ''}`, 'Pas un mot au micro', `${mu.length > 1 ? 'Ils ont siégé' : 'Siège'} pour au moins 1 000 scrutins sans une seule prise de parole en séance.`, 'Le travail en commission n’est pas compté ici, et certains viennent d’arriver.', '#/palmares/mots?ordre=pire', 'Voir le classement'])
    return o
  })
  const NAT = { Gênant: 'Le chiffre pose une vraie question.', Rigolo: 'Vrai, vérifiable, et sans grande conséquence.', Trompeur: 'Vrai, mais il ne dit pas ce qu’il a l’air de dire.' }

  // 2. Corrélations : [x, y, titre, sens attendu]. Si les données changent de sens, le titre redevient neutre.
  // recit : l'histoire tentante. pourquoi : l'explication, affichée seulement si le verdict est toujours celui attendu (v).
  const PAIRES = [
    { a: 'cosign', b: 'gagne', s: -1, v: 'groupe', t: 'Signer porte malheur ?', recit: 'Plus un député cosigne d’amendements, moins il se retrouve du côté des gagnants.', pourquoi: 'Certains groupes d’opposition cosignent en bloc et perdent plus de votes. Entre collègues d’un même groupe, signer davantage ne change pas grand-chose.' },
    { a: 'court', b: 'amdtx', s: 1, v: 'groupe', t: 'La politesse fait passer les amendements ?', recit: 'Plus un député emploie de mots courtois, plus ses amendements sont adoptés.', pourquoi: 'Les groupes les plus courtois sont aussi ceux qui gagnent le plus de votes. C’est leur poids politique qui compte, pas les formules de politesse.' },
    { a: 'abst', b: 'loy', s: 1, v: 'inverse', t: 'S’abstenir, une preuve de loyauté ?', recit: 'Les députés qui s’abstiennent beaucoup sont un peu plus fidèles à leur groupe.', pourquoi: 'Des groupes très disciplinés s’abstiennent souvent, sur consigne. Mais dans un même groupe, celui qui s’abstient plus que ses collègues s’écarte justement de la ligne.' },
    { a: 'age', b: 'host', s: -1, v: 'tient', t: 'On s’assagit avec l’âge ?', recit: 'Plus un député est âgé, moins il emploie de mots hostiles.', pourquoi: 'C’est encore vrai entre membres d’un même groupe, un peu moins nettement. Âge, génération ou expérience : les données ne tranchent pas.' },
    { a: 'anc', b: 'sol', s: -1, v: 'tient', t: 'L’expérience éloigne-t-elle des votes ?', recit: 'Plus un député a d’années de mandat, moins il participe aux votes importants.', pourquoi: 'Le lien existe dans tous les cas, sans être fort. Responsabilités, habitude ou lassitude : rien ici ne permet de choisir.' },
    { a: 'anc', b: 'inter', s: 1, v: 'tient', t: 'Les anciens chahutent plus ?', recit: 'Plus un député a d’années de mandat, plus il lance de remarques sans micro.', pourquoi: 'Le lien est même un peu plus net à groupe égal. Connaître la maison aide peut-être à s’y sentir chez soi.' },
    { a: 'anc', b: 'rev', s: -1, v: 'tient', t: 'Les nouveaux gagnent plus à côté ?', recit: 'Moins un député a d’ancienneté, plus il déclare de revenus annexes.', pourquoi: 'Le lien est réel, l’histoire est fausse : la déclaration remonte cinq ans en arrière, donc un nouvel élu y inscrit souvent son ancien métier.' },
    { a: 'part', b: 'fix', s: 1, v: 'meme', t: 'Les assidus se trompent plus ?', recit: 'Plus un député vote, plus il déclare s’être trompé de bouton.', pourquoi: 'Logique : qui vote plus a plus d’occasions de se tromper. Ne pas voter reste la meilleure façon de ne jamais faire d’erreur.' },
    { a: 'lettre', b: 'part', s: 0, v: 'hasard', t: 'Les noms en A plus assidus que les noms en Z ?', recit: 'Le nom de famille influencerait la présence aux votes.', pourquoi: 'Aucun lien, et c’est rassurant : ce test absurde vérifie que la méthode ne trouve pas quelque chose partout.' },
    { a: 'lnom', b: 'mots', s: 0, v: 'hasard', t: 'Nom à rallonge, discours à rallonge ?', recit: 'Plus un nom est long, plus son porteur parlerait.', pourquoi: 'Aucun lien. Second test absurde, même conclusion.' },
  ]
  const tests = PAIRES.map((z) => {
    const r = analyser(deps, z.a, z.b), ok = !z.s || r.r * z.s >= .1
    return { ...z, r: r.r, rg: r.rg, v: r.v, ...(ok ? {} : { t: `${VARS[z.a].s} et ${VARS[z.b].s.toLowerCase()}`, recit: 'Le lien observé auparavant n’apparaît plus dans les données actuelles.' }), pourquoi: ok && r.v === z.v ? z.pourquoi : VERDICTS[r.v][1] }
  })
  let x = $derived(VARS[q.x] ? q.x : 'cosign'), y = $derived(VARS[q.y] ? q.y : 'gagne'), an = $derived(analyser(deps, x, y))
  const sg = (r) => (r > 0 ? '+' : r < 0 ? '−' : '') + Math.abs(r).toLocaleString('fr-FR', { minimumFractionDigits: 2, maximumFractionDigits: 2 })
  const phrase = (r) => (Math.abs(r) < .1 ? 'aucun lien' : `lien ${force(r)}, ${r > 0 ? 'les deux montent ensemble' : 'l’un monte quand l’autre baisse'}`)
  let scat = $state(null)
  const voir = (a, z) => { setQuery({ x: a, y: z }); scat?.scrollIntoView({ behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth', block: 'start' }) }
  // Le piège : croiser assez de variables absurdes finit toujours par « trouver » quelque chose.
  const piege = (() => {
    const l = Object.keys(ABSURDES).flatMap((a) => Object.keys(M).map((z) => { const r = analyser(deps, a, z); return { a, b: z, p: r.pg, r: r.rg } }))
    return { n: l.length, ok: l.filter((z) => z.p < .05).length, top: l.sort((s, t) => s.p - t.p).slice(0, 4) }
  })()
</script>
<div class="head"><h1>Bizarreries</h1><p class="lead">Les phénomènes étonnants repérés dans les données, et les corrélations trop belles pour être vraies. Pour chaque chiffre, on dit s'il est gênant, rigolo ou trompeur.</p></div>

<section class="sect" style="margin-top:0"><h2>Les phénomènes</h2>
  <p>{#each Object.entries(NAT) as [k, d], i}{i ? ' ' : ''}<b>{k}</b> : {d.toLowerCase()}{/each}</p>
  <div class="faits">{#each faits as [n, c, t, d, mais, h, l]}<article class="panel"><span class="nat n{n[0]}" title={NAT[n]}>{n}</span><b class="num">{c}</b><h3>{t}</h3><p>{d}</p><p class="mais"><b>À savoir</b> {mais}</p><a href={h}>{l}</a></article>{/each}</div>
</section>

<section class="sect"><h2>Les corrélations douteuses</h2>
  <p>Deux chiffres qui bougent ensemble font une belle histoire. Est-elle vraie ? Pour chacune, deux mesures :</p>
  <ul class="mode"><li><b>Tous les députés</b> : on compare tout le monde. 0, aucun lien ; +1, les deux montent toujours ensemble ; −1, l'un monte quand l'autre baisse.</li><li><b>À groupe égal</b> : on ne compare que des députés du même groupe politique. Si le lien disparaît, il venait du groupe, pas de la personne.</li></ul>
  <div class="panel hist">{#each tests as z}<article class={{ act: z.a === x && z.b === y }}>
    <div><h3>{z.t}</h3><p><b>L'histoire</b> {z.recit}</p><p><b>En réalité</b> {z.pourquoi}</p></div>
    <dl><dt>Tous les députés</dt><dd class="num">{sg(z.r)}</dd><dt>À groupe égal</dt><dd class="num">{sg(z.rg)}</dd></dl>
    <div class="fin"><span class="ver {z.v}" title={VERDICTS[z.v][1]}>{VERDICTS[z.v][0]}</span><button class="btn" onclick={() => voir(z.a, z.b)}>Voir le graphique</button></div></article>{/each}</div>
  <div class="grid side" style="margin-top:16px;scroll-margin-top:64px" bind:this={scat}>
    <div class="panel"><header><h3>Fabriquez votre corrélation</h3></header>
      <div class="controls">{#each [['x', x, 'Horizontal'], ['y', y, 'Vertical']] as [k, v, l]}<label>{l} <select value={v} onchange={(e) => setQuery({ x, y, [k]: e.target.value })}><optgroup label="Sans aucun rapport">{#each Object.keys(ABSURDES) as z}<option value={z}>{VARS[z].s}</option>{/each}</optgroup><optgroup label="Indicateurs">{#each Object.keys(M) as z}<option value={z}>{VARS[z].s}</option>{/each}</optgroup></select></label><Info c={{ t: VARS[v].s, l: [VARS[v].d], w: VARS[v].w ?? 'Ne dit rien du travail parlementaire : elle sert à montrer ce que le hasard fabrique.' }} />{/each}</div>
      {#if x === y}<p class="mut">Choisissez deux chiffres différents.</p>{:else}<Nuage pts={an.pts} a={x} b={y} />{/if}</div>
    {#if x !== y}<div class="panel res"><span class="ver {an.v}">{VERDICTS[an.v][0]}</span><p>{VERDICTS[an.v][1]}</p>
      <dl><dt>Tous les députés</dt><dd><b class="num">{sg(an.r)}</b> {phrase(an.r)}</dd><dt>À groupe égal</dt><dd><b class="num">{sg(an.rg)}</b> {phrase(an.rg)}</dd><dt>Députés comparés</dt><dd><b class="num">{an.n}</b></dd></dl>
      <p class="note">0 : aucun rapport. +1 ou −1 : l'un suit parfaitement l'autre. Corrélation ne veut pas dire cause.</p></div>{/if}
  </div>
  <div class="panel piege"><div><b class="num">{piege.ok} sur {piege.n}</b></div><div><h3>Le hasard aussi trouve des scoops</h3><p>Nous avons croisé {Object.keys(ABSURDES).length} variables absurdes (alphabet, longueur du nom, numéros de département et de circonscription) avec {Object.keys(M).length} indicateurs, à groupe égal. {piege.ok} résultats passent le seuil habituel de « significativité » à 5 %. Le hasard seul en donnerait environ {Math.round(piege.n * .05)}, et une trouvaille en entraîne d'autres, car les indicateurs se ressemblent. Prochaine étude choc :</p>
    <ul>{#each piege.top as z}<li><button onclick={() => voir(z.a, z.b)}>{VARS[z.a].s} et {VARS[z.b].s.toLowerCase()}</button> <span class="mut">({sg(z.r)} à groupe égal)</span></li>{/each}</ul></div></div>
</section>
<style>
  .mode { margin: 0 0 14px; padding-left: 18px; color: var(--page-ink2); max-width: 78ch; display: grid; gap: 4px; }
  .hist { padding: 4px 22px; } .hist article { display: grid; grid-template-columns: minmax(0, 1fr) 185px 150px; gap: 8px 28px; padding: 18px 0; border-bottom: 1px solid var(--line2); align-items: center; } .hist article:last-child { border: 0; } .hist p { font-size: .92rem; margin-top: 5px; } .hist p b { color: var(--ink2); font-weight: 600; margin-right: 3px; }
  .hist dl { grid-template-columns: 1fr auto; gap: 4px 10px; align-items: baseline; } .hist dt { margin: 0; } .hist dd { font-size: 1.05rem; text-align: right; } .fin { display: grid; gap: 9px; justify-items: start; } .fin .btn { padding: 4px 10px; font-size: .84rem; }
  @media (max-width: 760px) { .hist article { grid-template-columns: minmax(0, 1fr); } .fin { display: flex; } }
  .faits { display: grid; grid-template-columns: repeat(auto-fill, minmax(min(100%, 380px), 1fr)); gap: 14px; margin-top: 14px; } .faits article { display: grid; gap: 7px; align-content: start; justify-items: start; } .faits .num { font-size: 2.1rem; line-height: 1; margin-top: 3px; } .faits p, .faits a { font-size: .92rem; } .mais { color: var(--ink2); } .faits a { font-weight: 600; }
  .nat, .ver { font-weight: 650; font-size: .8rem; padding: 3px 9px; border-radius: 4px; white-space: nowrap; background: var(--line2); color: var(--ink); } .nG { background: #fbe3df; color: #8f2417; } .nR { background: #fff0bd; color: #6a4a00; } .nT { background: #dfe8f8; color: #234680; }
  .tient { background: #dcf0e5; color: #14583a; } .inverse, .cache { background: #fbe3df; color: #8f2417; } .groupe { background: #fff0bd; color: #6a4a00; }
  .res { align-self: start; display: grid; gap: 12px; justify-items: start; } .res .ver { font-size: 1.1rem; padding: 5px 12px; } dl { margin: 0; display: grid; gap: 2px; } dt { color: var(--ink2); font-size: .85rem; margin-top: 8px; } dd { margin: 0; font-size: .92rem; } dd b { font-size: 1.35rem; margin-right: 6px; }
  .piege { margin-top: 16px; display: grid; grid-template-columns: auto minmax(0, 1fr); gap: 26px; } .piege .num { font-size: 2.1rem; } .piege ul { margin: 8px 0 0; padding-left: 18px; font-size: .92rem; } .piege button { border: 0; background: none; padding: 0; text-decoration: underline; text-underline-offset: 3px; text-align: left; }
  @media (max-width: 760px) { .piege { grid-template-columns: minmax(0, 1fr); gap: 20px; } }
</style>
