<script>
  import Mot from '../ui/Mot.svelte'
  import { app, byId, load, scrutins, G } from '../lib/store.svelte.js'
  import { M, aide, label } from '../lib/metrics.js'
  import { pc, int, day, month, POS, url, heures, dec } from '../lib/fmt.js'
  import Gr from '../ui/Gr.svelte'
  import Dep from '../ui/Dep.svelte'
  import Line from '../ui/Line.svelte'
  import Bars from '../ui/Bars.svelte'
  import Interets from '../ui/Interets.svelte'
  import { tip } from '../ui/tip.svelte.js'
  import Info from '../ui/Info.svelte'
  let id = $derived(app.route.parts[1]), x = $derived(byId[id]), d = $state(null), sc = $state(null), err = $state(false)
  scrutins().then((s) => (sc = s))
  $effect(() => { const u = id; d = null; err = false; load(`depute/${u}`).then((r) => { if (u === id) d = r }).catch(() => (err = true)) })
  let med = $derived((k) => { const v = app.deps.filter((y) => y.actif && y.g === x.g && y[k] != null && y.nb >= 500).map((y) => y[k]).sort((a, b) => a - b); return v[v.length >> 1] })
  const keys = ['part', 'sol', 'jours', 'com', 'loy', 'abst', 'deleg', 'gagne', 'mots', 'inter', 'amd', 'amdtx']
  let elle = $derived(x?.civ === 'Mme')
  // Portrait en une phrase, construit uniquement à partir des rangs calculés.
  let bio = $derived.by(() => {
    if (!d || !x) return ''
    const r = d.rangs, n = r.part?.[1], o = [], hi = (k, p = .1) => r[k] && r[k][0] <= r[k][1] * p, lo = (k, p = .1) => r[k] && r[k][0] > r[k][1] * (1 - p), P = elle ? 'Elle' : 'Il'
    if (app.roast) {
      if (lo('part')) o.push(`${P} vote si rarement que son bouton est encore sous garantie`)
      if (hi('part')) o.push(`${P} vote tellement qu'on soupçonne un lit de camp sous le pupitre`)
      if (hi('inter')) o.push(`${int(x.inter)} interjections au compteur : la salle entière connaît le son de sa voix`)
      if (hi('mots')) o.push(`${int(x.mots)} mots prononcés, et toujours pas de résumé`)
      if (lo('mots')) o.push(`${int(x.mots)} mots en tout : un trajet en taxi est plus bavard`)
      if (hi('abst')) o.push('au moment de choisir, son courage consulte')
      if (lo('loy')) o.push('son président de groupe prend un comprimé avant chaque vote')
      if (hi('loy') && x.g !== 'NI') o.push('son indépendance d’esprit est actuellement en réparation')
      if (hi('host')) o.push('son vocabulaire est interdit aux moins de 16 ans')
      if (hi('court')) o.push('sa politesse épuise les sténographes')
      if (hi('fix', .06)) o.push(`${x.fix} fois, la faute au bouton`)
      if (x.contra >= 8) o.push(`${x.contra} votes contre sa propre signature`)
      if (hi('amd')) o.push(`${int(x.amd)} amendements : les arbres ont peur`)
      if (hi('deleg')) o.push('vote beaucoup, mais surtout avec la main des autres')
      if (!o.length) o.push(`Rien à signaler, et c'est peut-être le pire : ${elle ? 'élue parfaitement moyenne' : 'élu parfaitement moyen'} sur tous nos indicateurs`)
    } else {
      if (r.part) o.push(`${P} a participé à ${pc(x.part)} des scrutins (rang ${r.part[0]} sur ${n})`)
      if (x.loy != null) o.push(`a suivi son groupe dans ${pc(x.loy)} de ses votes`)
      if (x.mots > 0) o.push(`a prononcé ${int(x.mots)} mots en séance`)
      if (x.amd) o.push(`a déposé ${int(x.amd)} amendements, dont ${int(x.amdok)} adoptés`)
    }
    return app.roast ? o.slice(0, 4).map((s) => s[0].toUpperCase() + s.slice(1) + '.').join(' ') : o.join(', ') + '.'
  })
  let S = $derived((n) => sc?.by[n])
  let weeks = $derived.by(() => { if (!d) return []; const by = {}; app.meta.jours.forEach((j, i) => { const m = j.slice(0, 7); (by[m] ??= []).push({ j, s: d.jours[i] }) }); return Object.entries(by) })
  let hist = $derived(sc && d ? sc.list.map((s, i) => ({ s, v: +d.votes[i] })).filter((z) => z.v > 0) : []), hq = $state(''), hv = $state(''), hl = $state(25)
  let hf = $derived(hist.filter((z) => (!hv || String(z.v) === hv) && (!hq || (z.s.t + ' ' + z.s.texte).toLowerCase().includes(hq.toLowerCase()))).toReversed())
</script>
{#if !x || err}
  <div class="head"><h1>Député introuvable</h1><p class="lead"><a href="#/deputes">Voir la liste des députés</a></p></div>
{:else}
<div class="id">
  {#key id}<img src={url.photo(id)} alt="" onerror={(e) => (e.currentTarget.style.visibility = 'hidden')} />{/key}
  <div>
    <h1>{x.n}</h1>
    <p class="meta"><Gr g={x.g} link /> <span>{G[x.g].n}</span></p>
    <p class="lead">{elle ? 'Députée' : 'Député'}, {x.dep}, {x.circo}<sup>{x.circo === '1' ? 're' : 'e'}</sup> circonscription. {x.age} ans{x.prof ? `, ${x.prof.toLowerCase()}` : ''}. {x.legs > 1 ? `${x.legs} législatures.` : 'Première législature.'}{x.actif ? '' : ` Ne siège plus depuis le ${day(x.au)}${d?.cause ? ` (${d.cause.split(' prévue')[0].toLowerCase()})` : ''}.`}</p>
    {#if x.role}<p class="warn">{x.role} : cette fonction réduit mécaniquement la participation aux votes et aux commissions.</p>{/if}
    {#if x.nb < 1000}<p class="warn">Siège depuis le {day(x.du)} : seulement {int(x.nb)} scrutins, les pourcentages sont fragiles.</p>{/if}
  </div>
  <div class="act"><a class="btn" href="#/duel/{id}">{app.roast ? 'Organiser un duel' : 'Comparer'}</a><a class="btn" href={url.dep(id)} target="_blank" rel="noopener">Fiche officielle</a></div>
</div>
{#if d}
<p class="bio">{bio}</p>
<div class="panel keys">
  {#each keys as k}{const m = $derived(med(k))}
    <div {@attach tip(aide(k, `Médiane du groupe : ${M[k].f(m)}`))}><span>{label(k, app.roast)} <Info c={aide(k, `Médiane du groupe : ${M[k].f(m)}`)} /></span><b class="num">{M[k].f(x[k])}</b>
      <div class="gauge">{#if d.rangs[k]}<i style="left:{100 * (1 - (d.rangs[k][0] - 1) / Math.max(1, d.rangs[k][1] - 1))}%"></i>{/if}</div><small>{d.rangs[k] ? `${d.rangs[k][0]}${d.rangs[k][0] === 1 ? 'er' : 'e'} sur ${d.rangs[k][1]}` : 'Non classé'}</small></div>
  {/each}
</div>

<section class="sect"><h2>{app.roast ? 'Pointage' : 'Présence'} <Info a="Présence" /></h2>
  <div class="grid g2">
    <div class="panel"><header><h3>Participation aux scrutins par mois <Info k="part" /></h3></header>
      <Line x={app.meta.mois} fx={month} f={(v) => Math.round(v) + ' %'} min={0} max={100} series={[{ n: x.nom, c: 'var(--accent)', v: d.mois.map((q) => (q[1] >= 10 ? q[0] : null)) }, { n: 'Tous', c: '#8792a8', v: app.meta.partMois }]} /></div>
    <div class="panel"><header><h3>Jours de scrutin <Info k="jours" /></h3><p>Rempli : au moins une trace physique (vote en personne, parole, commission). Vide : aucune trace.</p></header>
      <div class="cal">{#each weeks as [m, js]}<div><span>{month(m)}</span><p>{#each js as j}{#if j.s !== '0'}<i class={{ on: j.s === '2' }} title="{day(j.j)} : {j.s === '2' ? 'actif' : 'aucune trace'}"></i>{/if}{/each}</p></div>{/each}</div></div>
  </div>
</section>

<section class="sect"><h2>{app.roast ? 'Ce que fait son doigt' : 'Votes'} <Info a="Votes" /></h2>
  <div class="grid g2">
    <div class="panel"><header><h3>{app.roast ? 'Coups de canif' : 'Votes contre la ligne de son groupe'} <Info k="ndiss" /></h3><p>{int(x.ndiss)} au total. Les votes sur des textes entiers d'abord.</p></header>
      <ul class="list">{#each d.diss.slice(0, 7) as [n, v, l]}{#if S(n)}<li><a href="#/scrutin/{n}">{S(n).t}</a> <span class="mut">{S(n).texte}, {day(S(n).d)}</span><br /><span class="v v{v}">{POS[v]}</span> <span class="mut">quand son groupe votait {POS[l]}</span></li>{/if}{:else}<li class="mut">Aucun.</li>{/each}</ul></div>
    <div class="grid" style="align-content:start">
      <div class="panel"><header><h3>Par thème</h3><p>Loyauté au groupe selon le sujet des textes.</p></header><Bars rows={d.themes.filter((t) => t[3] != null).map((t) => ({ k: t[0], v: t[3], t: { t: t[0], l: [`Participation ${pc(t[1])}`, `Vote pour ${pc(t[2])}`, `Conforme au groupe ${pc(t[3])}`] } }))} f={pc} max={100} lab="160px" /></div>
      {#if d.contra.length || d.fix.length}<div class="panel"><header><h3>{app.roast ? 'Pièces à conviction' : 'Contradictions et corrections'}</h3></header><ul class="list">
        {#each d.contra.slice(0, 4) as [n, a]}{#if S(n)}<li>A voté <span class="v v3">contre</span> un amendement {a ? 'dont il ou elle est auteur' : 'cosigné'} : <a href="#/scrutin/{n}">{S(n).t}</a> <span class="mut">{day(S(n).d)}</span></li>{/if}{/each}
        {#each d.fix.slice(0, 4) as [n, v, w]}{#if S(n)}<li>Enregistré <span class="v v{v}">{POS[v]}</span>, a déclaré avoir voulu voter <span class="v v{w}">{POS[w]}</span> : <a href="#/scrutin/{n}">{S(n).t}</a> <span class="mut">{day(S(n).d)}</span></li>{/if}{/each}</ul>
        {#if d.contra.length}<p class="note">Un vote contre sa signature peut s'expliquer : amendement modifié par un sous-amendement, retiré puis repris par un autre, ou erreur de vote.</p>{/if}</div>{/if}
    </div>
  </div>
  <details class="panel" style="margin-top:16px"><summary><b>Tous ses votes</b> <span class="mut">({int(hist.length)} scrutins pendant son mandat)</span></summary>
    <div class="controls" style="margin-top:12px"><input type="search" bind:value={hq} placeholder="Mot du titre ou du texte" aria-label="Filtrer ses votes" /><select bind:value={hv} aria-label="Position"><option value="">Toutes positions</option>{#each [1, 2, 3, 4, 5] as v}<option value={String(v)}>{POS[v]}</option>{/each}</select></div>
    <table><tbody>{#each hf.slice(0, hl) as z}<tr><td class="mut" style="white-space:nowrap">{day(z.s.d)}</td><td><a href="#/scrutin/{z.s.n}">{z.s.t}</a> <span class="mut">{z.s.texte}</span></td><td class="v v{z.v}">{POS[z.v]}</td></tr>{/each}</tbody></table>
    {#if hf.length > hl}<button class="btn" style="margin-top:10px" onclick={() => (hl += 100)}>Afficher la suite</button>{/if}</details>
</section>

<section class="sect"><h2>{app.roast ? 'Ses fréquentations' : 'Proximités'} <Info a="proximites" /></h2>
  <div class="grid g3">
    <div class="panel"><header><h3>{app.roast ? 'Âmes sœurs d’en face' : 'Votes les plus proches, hors de son groupe'} <Info a="identiques" /></h3></header><ul class="list">{#each d.ailleurs as [u, s, n]}<li class="row"><Dep id={u} /><a class="num" href="#/duel/{id}/{u}">{pc(s)}</a></li>{/each}</ul></div>
    <div class="panel"><header><h3>{app.roast ? 'Signent ensemble en douce' : 'Cosignataires hors de son groupe'} <Info a="cosignes" /></h3></header><ul class="list">{#each d.cosign as [u, n]}<li class="row"><Dep id={u} /><span class="num">{n}</span></li>{:else}<li class="mut">Moins de 5 cosignatures communes avec chaque député d'un autre groupe.</li>{/each}</ul></div>
    <div class="panel"><header><h3>{app.roast ? 'Jumeaux et faux frères' : 'Dans son groupe : plus proches, plus éloignés'}</h3></header><ul class="list">{#each [...d.proches.slice(0, 3), ...d.loin.slice(0, 2)] as [u, s, n]}<li class="row"><Dep id={u} /><a class="num" href="#/duel/{id}/{u}">{pc(s)}</a></li>{/each}</ul></div>
  </div>
</section>

<section class="sect"><h2>{app.roast ? 'Au micro (et sans micro)' : 'Prises de parole'} <Info a="Parole" /></h2>
  <div class="grid g3">
    <div class="panel"><header><h3>{app.roast ? 'Ses marottes' : 'Mots caractéristiques'} <Info a="vocabulaire" /></h3><p>Mots employés nettement plus que par les autres députés.</p></header>{#if d.voc.length}<p class="voc">{#each d.voc as w}<span>{w}</span>{/each}</p>{:else}<p class="mut">Pas assez de prises de parole.</p>{/if}
      {#if d.tics.length}<h3 style="margin:14px 0 4px">{app.roast ? 'Disques rayés' : 'Expressions récurrentes'}</h3><ul class="list">{#each d.tics as [t, n]}<li class="row"><span>« {t} »</span><span class="num">{n}</span></li>{/each}</ul>{/if}</div>
    <div class="panel"><header><h3>{app.roast ? 'Le bruit' : 'Ambiance'}</h3></header><table><tbody>
      <tr><td><Mot k="min">Temps de parole estimé</Mot></td><td class="r num">{heures(x.min)}</td></tr><tr><td><Mot k="inter">Interjections lancées</Mot></td><td class="r num">{int(x.inter)}</td></tr><tr><td><Mot k="subies">Interjections subies</Mot></td><td class="r num">{int(x.subies)}</td></tr><tr><td><Mot k="appl">Applaudissements</Mot></td><td class="r num">{int(x.appl)}</td></tr><tr><td><Mot a="applx">dont venus d'autres groupes</Mot></td><td class="r num">{int(x.applx)}</td></tr><tr><td><Mot k="rires">Rires et sourires</Mot></td><td class="r num">{int(x.rires)}</td></tr><tr><td><Mot k="rappels">Rappels au règlement</Mot></td><td class="r num">{int(x.rappels)}</td></tr></tbody></table>
      {#if d.long[1]}<p class="note" style="margin-top:8px">Plus longue intervention : {int(d.long[0])} mots le {day(d.long[1])}{d.long[2] ? `, ${d.long[2]}` : ''}.</p>{/if}</div>
    <div class="panel"><header><h3>{app.roast ? 'Ses meilleurs ennemis' : 'Coupe la parole à'}</h3></header><ul class="list">{#each d.coupe as [u, n]}<li class="row"><Dep id={u} /><span class="num">{n}</span></li>{:else}<li class="mut">Personne.</li>{/each}</ul>
      {#if d.bancs.length}<h3 style="margin:12px 0 4px">{app.roast ? 'Son répertoire' : 'Interjections favorites'}</h3><ul class="list">{#each d.bancs.slice(0, 5) as [t, n]}<li class="row"><span>« {t} »</span><span class="num">{n}</span></li>{/each}</ul>{/if}</div>
  </div>
</section>

<section class="sect"><h2>{app.roast ? 'La paperasse' : 'Travail législatif'} <Info a="Production" /></h2>
  <div class="grid g3">
    <div class="panel"><header><h3>Sort de ses {int(x.amd)} amendements</h3></header><Bars rows={[['adopte', 'Adoptés'], ['rejete', 'Rejetés'], ['tombe', 'Tombés'], ['retire', 'Retirés'], ['nonsoutenu', 'Non soutenus'], ['irrecevable', 'Irrecevables'], ['autre', 'En attente']].map(([k, l]) => ({ k: l, v: d.am[k] }))} f={int} lab="100px" />
      {#if d.sources.length}<h3 style="margin:14px 0 4px">Sources citées dans ses exposés <Info a="organisations" /></h3><p class="voc">{#each d.sources as [s, n]}<span>{s} ({n})</span>{/each}</p>{/if}</div>
    <div class="panel"><header><h3>Propositions déposées ({x.ppl})</h3></header><ul class="list">{#each d.ppl.slice(0, 7) as [t, dt, u, ok]}<li>{#if u}<a href={url.dossier(u)} target="_blank" rel="noopener">{t}</a>{:else}{t}{/if} <span class="mut">{day(dt)}{ok ? ', promulguée' : ''}</span></li>{:else}<li class="mut">Aucune.</li>{/each}</ul></div>
    <div class="panel"><header><h3>Questions ({int(x.qe + x.qag + x.qosd)})</h3>{#if d.qcop}<p>{d.qcop} de ses questions écrites {d.qcop > 1 ? 'reprennent' : 'reprend'} un texte presque identique à celui d'autres députés.</p>{/if}</header><ul class="list">{#each d.q.slice(0, 7) as [t, n, dt, o, dl]}<li><a href={url.q(t, n)} target="_blank" rel="noopener">{o || 'Sans titre'}</a> <span class="mut">{day(dt)}{t === 'qe' ? (dl != null ? `, réponse en ${dl} jours` : ', sans réponse') : ''}</span></li>{:else}<li class="mut">Aucune.</li>{/each}</ul></div>
  </div>
</section>

<section class="sect"><h2>{app.roast ? 'Argent et autres loisirs' : "Déclaration d'intérêts"}</h2>
  {#if d.hatvp}<Interets h={d.hatvp} lien={d.hatvp_url} />{:else}<div class="panel"><p>Aucune déclaration exploitable dans les données ouvertes de la HATVP. {d.hstat.length ? `Statut le plus récent : ${d.hstat[0][1].toLowerCase()}.` : ''} Une déclaration peut exister au format PDF ou être en cours de publication. {#if d.hatvp_url}<a href={d.hatvp_url} target="_blank" rel="noopener">Voir la fiche HATVP</a>{/if}</p></div>{/if}
  {#if d.deports.length}<div class="panel" style="margin-top:16px"><header><h3>Déports déclarés <Info a="deports" /></h3><p>Textes sur lesquels il ou elle a choisi de ne pas intervenir.</p></header><ul class="list">{#each d.deports as p}<li><b>{p.cible}</b> <span class="mut">{day(p.le)}</span><br />{p.motif || p.portee}</li>{/each}</ul></div>{/if}
</section>

<section class="sect"><h2>Fonctions</h2><div class="panel cols">
  {#each [['Commission', d.commissions], ['Autres instances', d.fonctions], ['Au Gouvernement', d.gouv], ['Organismes extérieurs', d.organismes], [app.roast ? 'Clubs de voyage (groupes d’amitié)' : "Groupes d'amitié", d.amities]] as [t, l]}{#if l.length}<div><h3>{t}</h3><ul class="list">{#each l as f}<li>{f.n} <span class="mut">{f.q !== 'Membre' ? f.q : ''}{f.du ? ` depuis le ${day(f.du)}${f.au ? `, jusqu'au ${day(f.au)}` : ''}` : ''}</span></li>{/each}</ul></div>{/if}{/each}
</div></section>
{:else}<p style="padding:40px 0">Chargement de la fiche…</p>{/if}
{/if}
<style>
  .id { display: grid; grid-template-columns: 128px minmax(0, 1fr) auto; gap: 24px; padding: 34px 0 16px; align-items: start; } .id img { width: 128px; height: 160px; object-fit: cover; border-radius: 8px; background: var(--page-line); } .id > div { display: grid; gap: 8px; } .meta { display: flex; gap: 8px; align-items: center; } .act { justify-items: end; }
  .warn { font-size: .88rem; border-left: 3px solid var(--page-link); padding-left: 10px; } .bio { font: 560 1.25rem/1.4 var(--disp); margin: 6px 0 20px; max-width: 60ch; }
  .keys { display: grid; grid-template-columns: repeat(auto-fill, minmax(150px, 1fr)); gap: 16px 22px; } .keys > div { display: grid; align-content: end; gap: 1px; } .keys span { font-size: .82rem; color: var(--ink2); line-height: 1.25; } .keys b { font-size: 1.4rem; } .keys small { font-size: .76rem; color: var(--ink2); }
  .gauge { height: 4px; border-radius: 2px; background: var(--line2); position: relative; margin: 3px 0; } .gauge i { position: absolute; width: 4px; height: 10px; top: -3px; background: var(--accent); border-radius: 2px; margin-left: -2px; }
  .cal { display: grid; grid-template-columns: repeat(auto-fill, minmax(118px, 1fr)); gap: 8px 14px; } .cal span { font-size: .75rem; color: var(--ink2); } .cal p { display: flex; flex-wrap: wrap; gap: 2px; } .cal i { width: 9px; height: 9px; border-radius: 2px; box-shadow: inset 0 0 0 1px #c3cbd8; } .cal i.on { background: var(--bar); box-shadow: none; }
  .voc { display: flex; flex-wrap: wrap; gap: 5px; } .voc span { background: var(--sunk); border-radius: 5px; padding: 3px 8px; font-size: .87rem; } summary { cursor: pointer; } .list li { font-size: .9rem; } .cols { columns: 300px; column-gap: 34px; } .cols > div { break-inside: avoid-column; margin-bottom: 16px; }
  @media (max-width: 720px) { .id { grid-template-columns: 84px minmax(0, 1fr); gap: 14px; } .id img { width: 84px; height: 105px; } .act { grid-column: 1 / -1; justify-items: start; display: flex !important; } }
</style>
