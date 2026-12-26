<script>
  import { app, byId, load, scrutins, setQuery } from '../lib/store.svelte.js'
  import { int, pc, day } from '../lib/fmt.js'
  import { M } from '../lib/metrics.js'
  import { bouts, classer, classerG, extrait, vivier, aideRang, fmtG } from '../lib/classements.js'
  import { ABSURDES, PLACE, VARS, VERDICTS, analyser, force } from '../lib/correlations.js'
  import Info from '../ui/Info.svelte'
  import Podium from '../ui/Podium.svelte'
  import Nuage from '../ui/Nuage.svelte'

  const deps = app.deps, m = app.meta, pool = vivier()
  let gr = $state(null), infl = $state(null), res = $state(null), deb = $state(null), sc = $state(null)
  load('groupes').then((x) => (gr = x)); load('influence').then((x) => (infl = x)); load('reseau').then((x) => (res = x)); load('debats').then((x) => (deb = x)); scrutins().then((x) => (sc = x.list))
  let q = $derived(app.route.q), nom = (u) => byId[u]?.n ?? 'un ancien député'

  // 1. Podiums : [clé, titre court, phrase des meilleurs, phrase des pires]
  const PODIUMS = [
    ['part', 'Présence aux votes', 'Quelqu’un devrait vérifier qu’ils ont une vie.', 'Le siège est tiède, mais pas grâce à eux.'],
    ['sol', 'Votes importants', 'Jamais malades le jour de la photo de classe.', 'Même le jour de la photo de classe.'],
    ['com', 'Commission', 'Ont leur mug dans la salle.', 'La commission a commencé sans eux. Et fini aussi.'],
    ['absownp', 'Vote sur son propre texte', 'Déposent un amendement et, tenez-vous bien, viennent le voter.', 'Déposer un amendement, puis ne pas venir voter dessus.'],
    ['nonsoutp', 'Amendements abandonnés', 'Aucun amendement laissé seul au bord de la route.', 'Appelé trois fois au micro, l’amendement attend toujours ses parents.'],
    ['contra', 'Signé puis renié', 'Lisent avant de signer. Une tradition qui se perd.', 'Relire avant de signer. Ou relire avant de voter.'],
    ['fix', 'Erreurs de bouton', 'Pour, contre, abstention : trois boutons, trois bonnes réponses.', 'Pour, contre : deux boutons, c’était beaucoup.'],
    ['host', 'Politesse du vocabulaire', 'On peut les inviter à Noël.', 'Les repas de famille doivent être animés.'],
  ]
  let p = $derived(PODIUMS.find((x) => x[0] === q.podium) ?? PODIUMS[0]), grp = $derived(q.vue === 'groupes'), b = $derived(bouts(p[0]))
  let cl = $derived(grp ? (gr ? classerG(gr, p[0]) : []) : classer(pool, p[0])), fv = $derived(grp ? fmtG(p[0]) : M[p[0]].f)

  // 2. Phénomènes : tout est calculé, le texte suit les chiffres.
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
    o.push(['Gênant', pc((100 * abs) / own), 'Des amendements orphelins de leur auteur', `Sur ${int(own)} votes portant sur un amendement identifié, son premier signataire était absent ${int(abs)} fois.`, 'Un collègue le défend souvent à sa place, et un même député peut avoir une commission au même moment.', '#/palmares/absownp?ordre=pire', 'Voir le classement'])
    const c = max('contra'); o.push(['Gênant', int(m.contra), 'Signé, puis voté contre', `Autant de fois où un député a voté contre un amendement qui portait sa signature. Record : ${c.n}, ${c.contra} fois.`, 'L’amendement a parfois été réécrit entre la signature et le vote. Parfois.', '#/palmares/contra?ordre=pire', 'Voir le classement'])
    const f = max('fix'); o.push(['Rigolo', int(m.fix), '« Je voulais voter l’inverse »', `Mises au point déposées après un vote. Record : ${f.n}, avec ${f.fix} rectifications. Le résultat, lui, ne bouge pas.`, 'Erreur de bouton ou remords : le compte rendu ne tranche pas.', '#/palmares/fix?ordre=pire', 'Voir le classement'])
    if (infl) { const z = infl.questions[0]; o.push(['Rigolo', `${z.n} copies`, 'La question écrite en papier carbone', `${z.a} députés de ${z.g.length} groupes ont envoyé presque mot pour mot la même question : « ${z.t} ». Au total, ${int(infl.nq)} séries de ce genre.`, 'Une organisation fournit souvent le modèle. C’est courant et légal, mais l’inspiration a un tampon.', '#/influence', 'Voir les séries']) }
    if (res) { const [u, w, n] = res.duels[0]; o.push(['Rigolo', int(n), 'Le vieux couple de l’hémicycle', `C’est le nombre de fois où ${nom(u)} (${byId[u]?.g}) a interpellé ${nom(w)} (${byId[w]?.g}) sans micro.`, 'Celui qui parle le plus se fait interrompre le plus : présider ou rapporter un texte expose.', '#/liens?vue=duels', 'Voir les duels']) }
    o.push(['Trompeur', pc(m.lfirn), 'LFI et RN, même bouton', 'C’est la part des scrutins où les deux groupes ont pris la même position majoritaire.', 'Voter contre le même texte ne veut pas dire être d’accord : deux oppositions refusent souvent la même chose pour des raisons contraires.', '#/groupes?a=LFI&b=RN', 'Comparer les groupes'])
    if (gr) { const z = gr.groupes.filter((x) => x.g !== 'NI').reduce((a, x) => (x.rate > a.rate ? x : a)); o.push(['Trompeur', int(z.rate), 'Des victoires restées à la maison', `Scrutins que ${z.n} aurait gagnés si tous ses absents étaient venus voter comme leur groupe. Record de l’Assemblée.`, 'Les autres groupes ont aussi des absents, et un grand groupe en a forcément plus. Si tout le monde venait, la plupart de ces résultats ne changeraient pas.', `#/groupes/${z.g}`, 'Voir le groupe']) }
    const mu = deps.filter((x) => x.actif && x.nb >= 1000 && x.mots === 0)
    if (mu.length) o.push(['Trompeur', `${mu.length} député${mu.length > 1 ? 's' : ''}`, 'Pas un mot au micro', `${mu.length > 1 ? 'Ils ont siégé' : 'Siège'} pour au moins 1 000 scrutins sans une seule prise de parole en séance.`, 'Le travail en commission n’est pas compté ici, et certains viennent d’arriver.', '#/palmares/mots?ordre=pire', 'Voir le classement'])
    return o
  })
  const NAT = { Gênant: 'Le chiffre pose une vraie question.', Rigolo: 'Vrai, vérifiable, et sans grande conséquence.', Trompeur: 'Vrai, mais il ne dit pas ce qu’il a l’air de dire.' }

  // 3. Corrélations : [x, y, titre, sens attendu]. Si les données changent de sens, le titre redevient neutre.
  const PAIRES = [
    ['place', 'inter', 'Dis-moi ton siège, je te dirai si tu cries', 1], ['cosign', 'gagne', 'Signer porte malheur', -1], ['court', 'amdtx', 'La politesse fait passer les amendements', 1], ['age', 'host', 'Le venin s’évapore avec l’âge', -1],
    ['anc', 'sol', 'L’expérience éloigne du bouton', -1], ['place', 'ppl', 'Les grands numéros de siège écrivent plus de lois', 1], ['anc', 'rev', 'Les nouveaux déclarent plus de revenus annexes', -1], ['mots', 'appl', 'Parlez, il en restera des applaudissements', 1], ['lettre', 'part', 'L’ordre alphabétique et l’assiduité', 0], ['lnom', 'mots', 'Un long nom, de longs discours ?', 0],
  ]
  const tests = PAIRES.map(([a, z, t, s]) => { const r = analyser(deps, a, z); return { a, b: z, r: r.r, rg: r.rg, v: r.v, t: s && (r.r * s < .1) ? `${VARS[a].s} et ${VARS[z].s.toLowerCase()}` : t } })
  let x = $derived(VARS[q.x] ? q.x : 'place'), y = $derived(VARS[q.y] ? q.y : 'inter'), an = $derived(analyser(deps, x, y))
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
<div class="head"><h1>Roast</h1><p class="lead">Podiums, bizarreries et corrélations douteuses. Les chiffres sont vrais et sourcés ; pour chacun, on dit s'il est gênant, rigolo ou trompeur.</p></div>

<section class="sect" style="margin-top:0"><h2>Les podiums</h2>
  <div class="controls" style="margin-top:12px">
    <div class="seg" role="group" aria-label="Épreuve">{#each PODIUMS as z}<button class={{ on: p === z }} aria-pressed={p === z} onclick={() => setQuery({ podium: z[0] })}>{z[1]}</button>{/each}</div>
    <div class="seg" role="group" aria-label="Qui classer"><button class={{ on: !grp }} aria-pressed={!grp} onclick={() => setQuery({ vue: '' })}>Députés</button><button class={{ on: grp }} aria-pressed={grp} onclick={() => setQuery({ vue: 'groupes' })}>Groupes</button></div>
  </div>
  {#if cl.length}<div class="panel">
    <header><h3>{M[p[0]].s} <Info c={aideRang(p[0], grp)} /></h3><p>{M[p[0]].d}</p></header>
    <div class="deux">{#each [['pos', 'Les meilleurs', b.debut, p[2], false], ['neg', 'Les pires', b.fin, p[3], true]] as [ton, t, z, pun, fin]}
      <div><h3 class={ton}>{t} <small>{z.t}</small></h3>{#if !grp}<p class="pun">{pun}</p>{/if}<Podium ex={extrait(cl, fin, 3)} {ton} f={fv} /></div>{/each}</div>
    <p class="note" style="margin-top:14px"><a class="btn" href="#/palmares/{p[0]}{grp ? '?vue=groupes' : ''}">Classement complet ({cl.length})</a></p>
    <p class="note" style="margin-top:10px">{grp ? 'Hors non-inscrits.' : 'Hors présidences et anciens ministres.'} Les congés maladie et maternité ne sont pas publiés : une dernière place peut avoir une excellente raison.</p>
  </div>{/if}
</section>

<section class="sect"><h2>Les phénomènes</h2>
  <p>{#each Object.entries(NAT) as [k, d], i}{i ? ' ' : ''}<b>{k}</b> : {d.toLowerCase()}{/each}</p>
  <div class="faits">{#each faits as [n, c, t, d, mais, h, l]}<article class="panel"><span class="nat n{n[0]}" title={NAT[n]}>{n}</span><b class="num">{c}</b><h3>{t}</h3><p>{d}</p><p class="mais"><b>À savoir</b> {mais}</p><a href={h}>{l}</a></article>{/each}</div>
</section>

<section class="sect"><h2>Les corrélations douteuses</h2>
  <p>On mesure le lien entre deux chiffres, de −1 à +1, puis on recommence en ne comparant que des députés d'un même groupe. C'est là que la plupart des belles histoires s'effondrent.</p>
  <div class="panel"><div class="scroll"><table><thead><tr><th>Ce qu'on pourrait raconter</th><th class="r nb">Lien brut</th><th class="r nb">À groupe égal</th><th>Verdict</th><th></th></tr></thead><tbody>
    {#each tests as z}<tr class={{ act: z.a === x && z.b === y }}><td><b>{z.t}</b><br /><span class="mut">{VARS[z.a].s}, {VARS[z.b].s.toLowerCase()}</span></td><td class="r num nb">{sg(z.r)}</td><td class="r num nb">{sg(z.rg)}</td><td><span class="ver {z.v}" title={VERDICTS[z.v][1]}>{VERDICTS[z.v][0]}</span></td><td class="r"><button class="btn" onclick={() => voir(z.a, z.b)}>Voir</button></td></tr>{/each}
  </tbody></table></div></div>
  <div class="grid side" style="margin-top:16px;scroll-margin-top:64px" bind:this={scat}>
    <div class="panel"><header><h3>Fabriquez votre corrélation</h3></header>
      <div class="controls">{#each [['x', x, 'Horizontal'], ['y', y, 'Vertical']] as [k, v, l]}<label>{l} <select value={v} onchange={(e) => setQuery({ x, y, [k]: e.target.value })}><optgroup label="Sans aucun rapport">{#each Object.keys({ ...ABSURDES, ...PLACE }) as z}<option value={z}>{VARS[z].s}</option>{/each}</optgroup><optgroup label="Indicateurs">{#each Object.keys(M) as z}<option value={z}>{VARS[z].s}</option>{/each}</optgroup></select></label><Info c={{ t: VARS[v].s, l: [VARS[v].d], w: VARS[v].w ?? 'Ne dit rien du travail parlementaire : elle sert à montrer ce que le hasard ou le plan de salle fabriquent.' }} />{/each}</div>
      {#if x === y}<p class="mut">Choisissez deux chiffres différents.</p>{:else}<Nuage pts={an.pts} a={x} b={y} />{/if}</div>
    {#if x !== y}<div class="panel res"><span class="ver {an.v}">{VERDICTS[an.v][0]}</span><p>{VERDICTS[an.v][1]}</p>
      <dl><dt>Lien brut</dt><dd><b class="num">{sg(an.r)}</b> {phrase(an.r)}</dd><dt>À groupe égal</dt><dd><b class="num">{sg(an.rg)}</b> {phrase(an.rg)}</dd><dt>Députés comparés</dt><dd><b class="num">{an.n}</b></dd></dl>
      <p class="note">0 : aucun rapport. +1 ou −1 : l'un suit parfaitement l'autre. Corrélation ne veut pas dire cause.</p></div>{/if}
  </div>
  <div class="panel piege"><div><b class="num">{piege.ok} sur {piege.n}</b></div><div><h3>Le hasard aussi trouve des scoops</h3><p>Nous avons croisé {Object.keys(ABSURDES).length} variables absurdes (alphabet, longueur du nom, numéros de département et de circonscription) avec {Object.keys(M).length} indicateurs, à groupe égal. {piege.ok} résultats passent le seuil habituel de « significativité » à 5 %. Le hasard seul en donnerait environ {Math.round(piege.n * .05)}, et une trouvaille en entraîne d'autres, car les indicateurs se ressemblent. Prochaine étude choc :</p>
    <ul>{#each piege.top as z}<li><button onclick={() => voir(z.a, z.b)}>{VARS[z.a].s} et {VARS[z.b].s.toLowerCase()}</button> <span class="mut">({sg(z.r)} à groupe égal)</span></li>{/each}</ul></div></div>
</section>
<style>
  .deux { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 26px 40px; } .deux h3 { font-size: 1.3rem; } .deux h3 small { font: 500 .85rem var(--text); color: var(--ink2); margin-left: 4px; } h3.pos { color: var(--pour); } h3.neg { color: var(--contre); } .pun { color: var(--ink2); font-size: .92rem; margin: 3px 0 18px; }
  .faits { display: grid; grid-template-columns: repeat(auto-fill, minmax(min(100%, 380px), 1fr)); gap: 14px; margin-top: 14px; } .faits article { display: grid; gap: 7px; align-content: start; justify-items: start; } .faits .num { font-size: 2.1rem; line-height: 1; margin-top: 3px; } .faits p, .faits a { font-size: .92rem; } .mais { color: var(--ink2); } .faits a { font-weight: 600; }
  .nat, .ver { font-weight: 650; font-size: .8rem; padding: 3px 9px; border-radius: 4px; white-space: nowrap; background: var(--line2); color: var(--ink); } .nG { background: #fbe3df; color: #8f2417; } .nR { background: #fff0bd; color: #6a4a00; } .nT { background: #dfe8f8; color: #234680; }
  .tient { background: #dcf0e5; color: #14583a; } .inverse, .cache { background: #fbe3df; color: #8f2417; } .groupe { background: #fff0bd; color: #6a4a00; } tr.act { background: var(--sunk); } td .btn { padding: 4px 10px; font-size: .84rem; }
  .res { align-self: start; display: grid; gap: 12px; justify-items: start; } .res .ver { font-size: 1.1rem; padding: 5px 12px; } dl { margin: 0; display: grid; gap: 2px; } dt { color: var(--ink2); font-size: .85rem; margin-top: 8px; } dd { margin: 0; font-size: .92rem; } dd b { font-size: 1.35rem; margin-right: 6px; }
  .piege { margin-top: 16px; display: grid; grid-template-columns: auto minmax(0, 1fr); gap: 26px; } .piege .num { font-size: 2.1rem; } .piege ul { margin: 8px 0 0; padding-left: 18px; font-size: .92rem; } .piege button { border: 0; background: none; padding: 0; text-decoration: underline; text-underline-offset: 3px; text-align: left; }
  @media (max-width: 640px) { .nb { display: none; } th, td { padding-left: 4px; padding-right: 4px; } }
  @media (max-width: 760px) { .deux, .piege { grid-template-columns: minmax(0, 1fr); gap: 20px; } }
</style>
