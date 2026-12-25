<script>
  import Info from '../ui/Info.svelte'
  import Mot from '../ui/Mot.svelte'
  import { app, G, ORDER, scrutins, votesOf, byId } from '../lib/store.svelte.js'
  import { day, int, pc, POS, url } from '../lib/fmt.js'
  import Hemi from '../ui/Hemi.svelte'
  import Gr from '../ui/Gr.svelte'
  import Dep from '../ui/Dep.svelte'
  let n = $derived(+app.route.parts[1]), sc = $state(null), v = $state(null), g = $state(''), only = $state('')
  scrutins().then((s) => (sc = s)); $effect(() => { const k = n; v = null; votesOf(k).then((r) => k === n && (v = r)) })
  let s = $derived(sc?.by[n])
  const C = { 2: 'var(--pour)', 3: 'var(--contre)', 4: 'var(--abst)' }
  let seated = $derived(v ? app.deps.filter((x) => v[x.id] > 0) : [])
  let rows = $derived(ORDER.map((q) => { const m = seated.filter((x) => x.g === q), c = [0, 0, 0, 0, 0, 0]; m.forEach((x) => c[v[x.id]]++); return { g: q, n: m.length, c, p: s ? +s.pos[G[q].k] : 0 } }).filter((r) => r.n))
  let rebels = $derived(seated.filter((x) => { const p = s ? +s.pos[G[x.g].k] : 0; return p && v[x.id] > 1 && v[x.id] < 5 && v[x.id] !== p }))
  let list = $derived(seated.filter((x) => (!g || x.g === g) && (!only || v[x.id] === +only)).toSorted((a, b) => a.nom.localeCompare(b.nom, 'fr')))
  let flip = $derived(s && s.k !== 'censure' ? rows.filter((r) => { const a = r.c[1]; return (r.p === 2 && !s.ok && s.p + a > s.c) || (r.p === 3 && s.ok && s.c + a >= s.p) }) : [])
</script>
{#if s}
<div class="head"><h1 style="font-size:clamp(1.5rem,3vw,2.3rem)">{s.t}</h1><p class="lead">{s.texte ? s.texte + '. ' : ''}Scrutin {s.n}, {day(s.d)}, {s.th.toLowerCase()}. <a href={url.scrutin(s.n)} target="_blank" rel="noopener">Source officielle</a>{#if s.am}, <a href={url.am(s.am)} target="_blank" rel="noopener">texte de l'amendement</a>{/if}</p>
  <div class="controls" style="margin:0">{#if sc.by[n - 1]}<a class="btn" href="#/scrutin/{n - 1}">Précédent</a>{/if}{#if sc.by[n + 1]}<a class="btn" href="#/scrutin/{n + 1}">Suivant</a>{/if}</div></div>
<div class="grid side">
  <div class="panel"><div class="big"><b class="num v {s.ok ? 'v2' : 'v3'}">{s.ok ? 'Adopté' : 'Rejeté'}</b><span><b class="num">{s.p}</b> pour</span>{#if s.k !== 'censure'}<span><b class="num">{s.c}</b> contre</span><span><b class="num">{s.a}</b> abstentions</span><span><b class="num">{int(rows.reduce((t, r) => t + r.c[1], 0))}</b> {app.roast ? 'aux abonnés absents' : 'absents'}</span>{/if}</div>
    {#if v}<Hemi list={seated} fill={(x) => (C[v[x.id]] ? { c: C[v[x.id]] } : { c: '#aab4c5', h: true })} info={(x) => [POS[v[x.id]]]} label="Vote de chaque député" />{/if}
    <p class="note">Vert : pour. Rouge : contre. Ocre : abstention. Vide : pas de vote.{s.k === 'censure' ? ' Pour une motion de censure, seuls les votes pour sont recensés.' : ''}</p></div>
  <div class="grid" style="align-content:start">
    {#if s.ad >= 0 || s.dem}<div class="panel">{#if s.ad >= 0}{const a = $derived(app.deps[s.ad])}<p>Amendement de <Dep id={a.id} />{#if v && v[a.id] === 1}<b class="v3">, {app.roast ? 'qui n’est pas venu le voter' : 'absent lors du vote'}</b>{/if}</p>{/if}{#if s.dem}<p class="mut">Scrutin public demandé par <Gr g={s.dem} link /></p>{/if}</div>{/if}
    {#if flip.length}<div class="panel"><header><h3>{app.roast ? 'Ils avaient piscine' : "L'absence a compté"} <Info a="flip" /></h3><p>Au complet et uni, chacun de ces groupes aurait inversé le résultat à lui seul, les autres votes étant inchangés.</p></header>{#each flip as r}<p><Gr g={r.g} link /> : {r.c[1]} absents pour {Math.abs(s.p - s.c)} voix d'écart</p>{/each}</div>{/if}
    <div class="panel"><header><h3>{app.roast ? 'Les rebelles du jour' : 'Votes contre la ligne de leur groupe'} ({rebels.length}) <Info a="rebelles" /></h3></header><ul class="list sc">{#each rebels as x}<li class="row"><Dep id={x.id} /><span class="v v{v[x.id]}">{POS[v[x.id]]}</span></li>{:else}<li class="mut">Aucun.</li>{/each}</ul></div>
  </div>
</div>
<div class="grid side" style="margin-top:16px">
  <div class="panel"><header><h2>Par groupe</h2></header><div class="scroll"><table><thead><tr><th>Groupe</th><th style="width:48%;min-width:90px"><Mot a="repartition">Répartition</Mot></th><th class="r"><Mot a="pour">Pour</Mot></th><th class="r"><Mot a="contre">Contre</Mot></th><th class="r"><Mot a="abstvote">Abst.</Mot></th><th class="r"><Mot a="absents">Absents</Mot></th></tr></thead><tbody>{#each rows as r}<tr><td><Gr g={r.g} link /></td><td><div class="st">{#each [2, 3, 4] as k}{#if r.c[k]}<i style="flex:{r.c[k]};background:{C[k]}"></i>{/if}{/each}{#if r.c[1] + r.c[5]}<i style="flex:{r.c[1] + r.c[5]};background:var(--line2)"></i>{/if}</div></td>{#each [2, 3, 4, 1] as k}<td class="r">{r.c[k]}</td>{/each}</tr>{/each}</tbody></table></div></div>
  <div class="panel"><div class="controls"><select bind:value={g} aria-label="Groupe"><option value="">Tous les groupes</option>{#each ORDER as q}<option>{q}</option>{/each}</select><select bind:value={only} aria-label="Position"><option value="">Toutes positions</option>{#each [2, 3, 4, 1, 5] as k}<option value={String(k)}>{POS[k]}</option>{/each}</select></div><ul class="list sc" style="max-height:420px">{#each list as x (x.id)}<li class="row"><Dep id={x.id} /><span class="v v{v[x.id]}">{POS[v[x.id]]}</span></li>{/each}</ul></div>
</div>
<p class="lead" style="font-size:.85rem;margin-top:10px">Les groupes affichés dans le détail nominatif sont les groupes actuels des députés.</p>
{:else if sc}<div class="head"><h1>Scrutin introuvable</h1><p class="lead"><a href="#/scrutins">Voir tous les scrutins</a></p></div>{/if}
<style>.big { display: flex; flex-wrap: wrap; gap: 6px 22px; align-items: baseline; margin-bottom: 8px; } .big b { font-size: 1.5rem; } .st { display: flex; gap: 2px; height: 14px; } .st i { border-radius: 2px; min-width: 2px; } .sc { max-height: 300px; overflow: auto; } .list li { font-size: .88rem; padding: 6px 0; }</style>
