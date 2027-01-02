<script>
  import { app, G } from '../../lib/store.svelte.js'
  import { day, int } from '../../lib/fmt.js'
  import { S, ORDRE, scrutins, votesDe, POS, CLS, COUL, url } from '../senat.svelte.js'
  import { A } from '../indic.js'
  import Hemi from '../../ui/Hemi.svelte'
  import Gr from '../../ui/Gr.svelte'
  import Info from '../../ui/Info.svelte'
  import Sen from '../Sen.svelte'
  let id = $derived(app.route.parts[2]), sc = $state.raw(null), v = $state.raw(null), g = $state(''), seul = $state('')
  scrutins().then((s) => (sc = s))
  let i = $derived(sc?.by[id]), s = $derived(sc?.list[i])
  $effect(() => { const k = id; v = null; if (s) votesDe(k).then((r) => k === id && (v = r)) })
  let assis = $derived(v ? S.sen.filter((x) => v[x.id]).sort((a, b) => a.nom.localeCompare(b.nom, 'fr')) : [])
  let rows = $derived(ORDRE.map((q) => { const c = [0, 0, 0, 0, 0]; for (const x of assis) if (x.g === q) c[v[x.id]]++; return { g: q, c, n: c[1] + c[2] + c[3] + c[4] } }).filter((r) => r.n))
  let rebelles = $derived(assis.filter((x) => { const p = s.g[x.g]; return p && v[x.id] < 4 && v[x.id] !== p }))
  let liste = $derived(assis.filter((x) => (!g || x.g === g) && (!seul || v[x.id] === +seul)))
</script>
{#if s}
<div class="head"><p><a href="#/senat/scrutins">Tous les scrutins du Sénat</a></p><h1 style="font-size:clamp(1.3rem,2.6vw,2rem);text-wrap:pretty">{s.t}</h1><p class="lead">Scrutin {id.split('-')[1]} de la session {id.split('-')[0]}-{+id.split('-')[0] + 1}, {day(s.d)}.{#if s.loi}&ensp;<a href="#/senat/texte/{s.loi}">{s.nom}</a>.{/if}&ensp;<a href={url.scrutin(id)} target="_blank" rel="noopener">Source officielle</a></p>
  <div class="controls" style="margin:0">{#if sc.list[i - 1]}<a class="btn" href="#/senat/scrutin/{sc.list[i - 1].id}">Précédent</a>{/if}{#if sc.list[i + 1]}<a class="btn" href="#/senat/scrutin/{sc.list[i + 1].id}">Suivant</a>{/if}</div></div>
<div class="grid side">
  <div class="panel"><div class="big"><b class="num {s.ok ? 'v2' : 'v3'}">{s.ok ? 'Adopté' : 'Rejeté'}</b><span><b class="num">{s.p}</b> pour</span><span><b class="num">{s.c}</b> contre</span><span><b class="num">{s.a}</b> abstentions</span></div>
    {#if v}<Hemi list={assis} ordre={ORDRE} rangs={9} lien="#/senat/senateur/" fill={(x) => (COUL[v[x.id]] ? { c: COUL[v[x.id]] } : { c: '#aab4c5', h: true })} info={(x) => [POS[v[x.id]]]} label="Vote de chaque sénateur" />{/if}
    <p class="note">Vert : pour. Rouge : contre. Ocre : abstention. Vide : pas de vote. Sauf scrutin solennel, un collègue dépose les bulletins de tout le groupe : ce plan montre des positions, pas des présences.</p></div>
  <div class="panel"><header><h3>Votes différents de leur groupe ({rebelles.length}) <Info c={A.rebelles} /></h3></header><ul class="list sc">{#each rebelles as x (x.id)}<li class="row"><Sen id={x.id} /><span class="v {CLS[v[x.id]]}">{POS[v[x.id]]}</span></li>{:else}<li class="mut">Aucun.</li>{/each}</ul></div>
</div>
<div class="grid side" style="margin-top:16px">
  <div class="panel"><header><h2>Par groupe</h2></header><div class="scroll"><table><thead><tr><th>Groupe</th><th style="width:45%;min-width:90px">Répartition</th><th class="r">Pour</th><th class="r">Contre</th><th class="r">Abst.</th><th class="r">Sans vote</th></tr></thead>
    <tbody>{#each rows as r}<tr><td><Gr g={r.g} link={r.g !== 'NI'} /></td><td><div class="st">{#each [1, 2, 3] as k}{#if r.c[k]}<i style="flex:{r.c[k]};background:{COUL[k]}"></i>{/if}{/each}{#if r.c[4]}<i style="flex:{r.c[4]};background:var(--line)"></i>{/if}</div></td>{#each r.c.slice(1) as n}<td class="r">{n || ''}</td>{/each}</tr>{/each}</tbody></table></div><p class="note" style="margin-top:10px">Groupes actuels des sénateurs, qui ont pu en changer depuis ce vote.</p></div>
  <div class="panel"><div class="controls"><select bind:value={g} aria-label="Groupe"><option value="">Tous les groupes</option>{#each ORDRE as q}<option value={q}>{G[q].n}</option>{/each}</select><select bind:value={seul} aria-label="Position"><option value="">Toutes positions</option>{#each [1, 2, 3, 4] as k}<option value={String(k)}>{POS[k]}</option>{/each}</select></div><ul class="list sc" style="max-height:420px">{#each liste as x (x.id)}<li class="row"><Sen id={x.id} /><span class="v {CLS[v[x.id]]}">{POS[v[x.id]]}</span></li>{/each}</ul><p class="note">{int(liste.length)} sénateurs</p></div>
</div>
{:else if sc}<div class="head"><h1>Scrutin introuvable</h1><p class="lead"><a href="#/senat/scrutins">Voir tous les scrutins</a></p></div>{/if}
<style>.big { display: flex; flex-wrap: wrap; gap: 6px 22px; align-items: baseline; margin-bottom: 8px; } .big b { font-size: 1.5rem; } .st { display: flex; gap: 2px; height: 14px; } .st i { border-radius: 2px; min-width: 2px; } .sc { max-height: 430px; overflow: auto; } .list li { font-size: .88rem; padding: 6px 0; } select { min-width: 0; }</style>
