<script>
  import Mot from '../ui/Mot.svelte'
  import { app, G, ORDER, load, scrutins, setQuery } from '../lib/store.svelte.js'
  import { pc, int, month, eur, dec, day } from '../lib/fmt.js'
  import Matrix from '../ui/Matrix.svelte'
  import Line from '../ui/Line.svelte'
  import Bars from '../ui/Bars.svelte'
  import Gr from '../ui/Gr.svelte'
  import Dep from '../ui/Dep.svelte'
  import { tip } from '../ui/tip.svelte.js'
  import Info from '../ui/Info.svelte'
  import { M } from '../lib/metrics.js'
  import France from '../ui/France.svelte'
  import { carte, zone, nomCirco } from '../lib/geo.js'
  let geo = $state.raw(null); carte().then((c) => (geo = c)).catch(() => {})
  const siege = Object.fromEntries(app.deps.filter((x) => x.actif).map((x) => [zone(x, 'circo'), x]))
  let d = $state(null), sc = $state(null); load('groupes').then((x) => (d = x)); scrutins().then((s) => (sc = s))
  let g = $derived(G[app.route.parts[1]] ? app.route.parts[1] : null), th = $derived(app.route.q.th ?? 'tout'), a = $derived(app.route.q.a ?? 'LFI'), b = $derived(app.route.q.b ?? 'RN')
  const cols = [['membres', 'Membres', int], ['femmes', 'Femmes', pc], ['age', 'Âge médian', int], ['part', 'Participation', pc], ['partsol', 'Votes importants', pc], ['com', 'Commission', pc], ['deleg', 'Délégations', pc], ['coh', 'Cohésion', pc], ['abst', 'Abstention', pc], ['gagne', 'Votes gagnants', pc], ['rate', 'Défaites évitables', int], ['dempart', 'Présence à ses scrutins', pc]]
  const defs = { coh: 'Part des votants du groupe qui suivent la position majoritaire, en moyenne par scrutin.', rate: "Scrutins perdus que le groupe aurait renversés à lui seul s'il avait été au complet et uni.", dempart: "Participation du groupe aux scrutins publics qu'il a lui-même demandés.", gagne: 'Part des scrutins où sa position (pour ou contre) est celle du résultat.', part: 'Part des votes exprimés sur tous ceux que ses députés auraient pu émettre lors des scrutins publics.', partsol: "Même calcul, limité aux scrutins solennels et aux votes sur l'ensemble d'un texte.", com: 'Valeur médiane de ses députés : part des réunions de commission permanente où ils sont pointés présents.', deleg: 'Part des votes du groupe exprimés par délégation à un collègue.', abst: 'Part des abstentions dans les votes exprimés du groupe.', membres: 'Députés actuellement rattachés au groupe, apparentés compris.', femmes: 'Part des femmes parmi ses membres actuels.', age: 'La moitié des membres est plus jeune, la moitié plus âgée.' }
  const pq = { coh: "Une cohésion forte rend le groupe prévisible et pèse dans les négociations. Une cohésion faible révèle des courants internes ou une liberté de vote.", rate: "Mesure le prix de l'absence. C'est un calcul théorique : si un groupe se mobilise, les autres le font souvent aussi.", dempart: "Demander un vote nominatif puis ne pas y venir est une contradiction facile à vérifier.", gagne: "Indique la proximité avec la majorité du moment, texte par texte.", part: "Montre qui occupe réellement le terrain. Un petit groupe présent peut peser plus qu'un grand groupe absent.", partsol: M.sol.w, com: M.com.w, deleg: "Montre la part des votes émis sans présence physique.", abst: M.abst.w, membres: "La taille fixe le temps de parole, les moyens et le poids dans les votes.", femmes: "À comparer à la moitié de la population et aux autres groupes.", age: "Situe le groupe par rapport aux autres et au reste du pays." }
  const aideG = (k, l) => ({ t: l, l: [defs[k]], w: pq[k] })
  let me = $derived(d?.groupes.find((x) => x.g === g))
  let pts = app.deps.filter((x) => x.actif && x.x != null)
  let hist = $derived(d ? Object.keys(d.accordsMois) : [])
  let members = $derived(app.deps.filter((x) => x.actif && x.g === g).toSorted((p, q) => (q.part ?? 0) - (p.part ?? 0)))
</script>
{#if d && !g}
<div class="head"><h1>Groupes politiques</h1><p class="lead">Cohésion, présence, alliances de vote et réactions en séance.</p></div>
<div class="grid side">
  <div class="panel"><header><h2>Carte des votes <Info a="carte" /></h2><p>Chaque point est un député, placé uniquement d'après ses votes : proches = votent pareil. L'axe horizontal explique {pc(app.meta.pca[0])} des différences, le vertical {pc(app.meta.pca[1])}.</p></header>
    <svg viewBox="0 0 720 400" role="img" aria-label="Carte des députés selon leurs votes"><line x1="360" x2="360" y1="6" y2="394" /><line x1="6" x2="714" y1="250" y2="250" />
      {#each pts as x (x.id)}<a href="#/depute/{x.id}" tabindex="-1" aria-label={x.n}><circle cx={360 + x.x * 300} cy={250 - x.y * 205} r="5" fill={G[x.g].c} {@attach tip(() => ({ t: `${x.n} (${x.g})`, l: [`Loyauté : ${pc(x.loy)}`, `Participation : ${pc(x.part)}`] }))} /></a>{/each}
      {#each ORDER.filter((q) => q !== 'NI') as q}{const m = $derived(pts.filter((x) => x.g === q))}{#if m.length}<text x={360 + (300 * m.reduce((t, x) => t + x.x, 0)) / m.length} y={250 - (205 * m.reduce((t, x) => t + x.y, 0)) / m.length + 5}>{q}</text>{/if}{/each}</svg></div>
  <div class="panel"><header><h2>Deux groupes face à face</h2><p>Part des scrutins où leurs positions majoritaires coïncident, par mois.</p></header>
    <div class="controls">{#each [['a', a], ['b', b]] as [k, v]}<select value={v} onchange={(e) => setQuery({ [k]: e.target.value })} aria-label="Groupe {k}">{#each ORDER.filter((q) => q !== 'NI') as q}<option>{q}</option>{/each}</select>{/each}</div>
    <p style="margin-bottom:8px"><b class="num" style="font-size:2rem">{pc(d.accords.tout[G[a].k][G[b].k][0])}</b> d'accord depuis 2024</p>
    <Line x={hist} fx={month} f={(v) => Math.round(v) + ' %'} min={0} max={100} series={[{ n: `${a} et ${b}`, c: 'var(--accent)', v: hist.map((m) => d.accordsMois[m][G[a].k][G[b].k]) }]} h={170} />
    <p class="note" style="margin-top:8px">Deux groupes opposés votent souvent « contre » le même texte pour des raisons contraires. <a href="#/scrutins?am={a}&b={b}">Voir ces scrutins</a></p></div>
</div>
<section class="sect"><h2>Accord entre groupes <Info a="accord" /></h2>
  <div class="panel"><div class="controls"><label>Sujet <select value={th} onchange={(e) => setQuery({ th: e.target.value })}><option value="tout">Tous les scrutins</option><option value="ensemble">Votes sur l'ensemble des textes</option>{#each Object.keys(d.accords).filter((k) => !['tout', 'ensemble'].includes(k)) as k}<option>{k}</option>{/each}</select></label></div>
    <Matrix v={(p, q) => d.accords[th][G[p].k][G[q].k][0]} f={(x) => Math.round(x)} lo={0} hi={100} diag={false} rowLabel="% d'accord" t={(p, q) => ({ t: `${p} et ${q}`, l: [`${pc(d.accords[th][G[p].k][G[q].k][0])} d'accord`, `${int(d.accords[th][G[p].k][G[q].k][1])} scrutins comparés`] })} onpick={(p, q) => setQuery({ a: p, b: q })} /></div></section>
<section class="sect"><h2>Tableau comparatif</h2>
  <div class="panel flat"><div class="scroll"><table><thead><tr><th>Groupe</th>{#each cols as [k, l]}<th class="r"><Mot c={aideG(k, l)}>{l}</Mot></th>{/each}</tr></thead><tbody>{#each d.groupes as r}<tr><td><Gr g={r.g} link /></td>{#each cols as [k, , f]}<td class="r">{r.g === 'NI' && ['coh', 'rate', 'dempart', 'gagne'].includes(k) ? '' : f(r[k])}</td>{/each}</tr>{/each}</tbody></table></div></div>
  <p class="cap">{defs.coh} {defs.rate}</p></section>
<section class="sect"><h2>Réactions en séance <Info a="reactions" /></h2>
  <div class="grid g2"><div class="panel"><header><h3>Applaudissements</h3><p>Lecture : le groupe en ligne applaudit un orateur du groupe en colonne. Applaudir les siens est exclu.</p></header><Matrix v={(p, q) => d.appl[G[p].k][G[q].k]} f={int} diag={false} rowLabel="applaudit" t={(p, q, x) => ({ t: `${p} applaudit ${q}`, l: [`${int(x)} fois`] })} /></div>
    <div class="panel"><header><h3>Interjections</h3><p>Le groupe en ligne interpelle un orateur du groupe en colonne.</p></header><Matrix v={(p, q) => d.inter[G[p].k][G[q].k]} f={int} diag={false} rowLabel="interrompt" t={(p, q, x) => ({ t: `${p} interrompt ${q}`, l: [`${int(x)} interjections`] })} /></div></div></section>
{:else if d}
<div class="head"><p><a href="#/groupes">Tous les groupes</a></p><h1>{me.n}</h1><p class="lead">{me.membres} membres, {pc(me.femmes)} de femmes, {dec(me.age)} ans d'âge médian.</p></div>
<div class="panel keys">{#each cols.slice(3) as [k, l, f]}<div {@attach tip(aideG(k, l))}><span>{l} <Info c={aideG(k, l)} /></span><b class="num">{f(me[k])}</b></div>{/each}</div>
<div class="grid g2" style="margin-top:16px">
  <div class="panel"><header><h3>Cohésion et participation par mois</h3></header><Line x={d.mois} fx={month} f={(v) => Math.round(v) + ' %'} min={0} max={100} series={[{ n: 'Cohésion', c: G[g].c, v: me.cohm }, { n: 'Participation', c: '#8792a8', v: me.partm }]} /></div>
  <div class="panel"><header><h3>Accord avec les autres groupes <Info a="accord" /></h3></header><Bars rows={ORDER.filter((q) => q !== g && q !== 'NI').map((q) => ({ g: q, v: d.accords.tout[G[g].k][G[q].k][0], c: G[q].c })).sort((p, q) => q.v - p.v)} f={pc} max={100} lab="62px" /></div>
  <div class="panel"><header><h3>Vocabulaire caractéristique <Info a="vocabulaire" /></h3><p>Mots nettement sur-employés par rapport aux autres groupes.</p></header><p class="voc">{#each me.voc as [w]}<span>{w}</span>{/each}</p><p class="note" style="margin-top:12px">Pour 1 000 mots : {dec(me.lex.hostile)} hostiles, {dec(me.lex.courtois)} courtois, {dec(me.lex.alarmiste)} alarmistes.</p></div>
  <div class="panel"><header><h3>Sort des amendements du groupe</h3></header><Bars rows={['Adoptés', 'Rejetés', 'Tombés', 'Retirés', 'Non soutenus', 'Irrecevables', 'En attente'].map((k, i) => ({ k, v: me.sorts[i] }))} f={int} lab="110px" /></div>
</div>
{#if me.rateex.length && sc}<section class="sect"><h2>Défaites évitables récentes</h2><p>{defs.rate}</p><div class="panel"><ul class="list">{#each me.rateex.toReversed() as n}{const s = $derived(sc.by[n])}<li class="row"><div><a href="#/scrutin/{n}">{s.t}</a> <span class="mut">{s.texte}, {day(s.d)}</span></div><span class="num">{s.p} à {s.c}</span></li>{/each}</ul></div></section>{/if}
{#if geo}<section class="sect"><h2>Où sont élus ses députés</h2><div class="panel"><div class="fr"><France {geo} niveau="circo" fond={(id) => (siege[id]?.g === g ? G[g].c : '#dde3ec')} aide={(id) => { const x = siege[id]; return x ? { t: nomCirco(x), l: [`${x.n} (${x.g})`] } : { t: 'Siège vacant' } }} choisir={(id) => siege[id] && (location.hash = `/depute/${siege[id].id}`)} label="Circonscriptions du groupe {me.n}" /></div><p class="note"><a href="#/cartes/groupe?n=circo">Tous les groupes sur la carte</a></p></div></section>{/if}
<section class="sect"><h2>Membres</h2><div class="panel"><div class="scroll"><table><thead><tr><th>Député</th><th class="r"><Mot k="part">Participation</Mot></th><th class="r"><Mot k="loy">Loyauté</Mot></th><th class="r"><Mot k="jours">Jours actifs</Mot></th><th class="r"><Mot k="amd">Amendements</Mot></th><th class="r"><Mot k="mots">Mots</Mot></th></tr></thead><tbody>{#each members as x}<tr><td><Dep id={x.id} /></td><td class="r">{pc(x.part)}</td><td class="r">{pc(x.loy)}</td><td class="r">{pc(x.jours)}</td><td class="r">{int(x.amd)}</td><td class="r">{int(x.mots)}</td></tr>{/each}</tbody></table></div></div></section>
{/if}
<style>.fr { max-width: 620px; margin: 0 auto; } svg { width: 100%; height: auto; } line { stroke: var(--line); } circle { stroke: var(--surface); stroke-width: 1.5; } a:hover circle { stroke: var(--ink); } text { font: 700 15px var(--text); fill: var(--ink); text-anchor: middle; paint-order: stroke; stroke: #fff; stroke-width: 4px; pointer-events: none; }
  thead th { background: var(--sunk); } .cap { color: var(--page-ink2); font-size: .85rem; margin-top: 8px; max-width: none !important; } .keys { display: grid; grid-template-columns: repeat(auto-fill, minmax(140px, 1fr)); gap: 16px; } .keys div { display: grid; } .keys span { font-size: .82rem; color: var(--ink2); } .keys b { font-size: 1.4rem; } .voc { display: flex; flex-wrap: wrap; gap: 5px; } .voc span { background: var(--sunk); padding: 3px 8px; border-radius: 5px; font-size: .88rem; }</style>
