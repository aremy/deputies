<script>
  import Info from '../ui/Info.svelte'
  import Mot from '../ui/Mot.svelte'
  import { app, G, ORDER, byId, load, setQuery } from '../lib/store.svelte.js'
  import { plain, int, dec, pc, month, day, url } from '../lib/fmt.js'
  import Line from '../ui/Line.svelte'
  import Bars from '../ui/Bars.svelte'
  import Dep from '../ui/Dep.svelte'
  import Gr from '../ui/Gr.svelte'
  let d = $state(null), w = $state(null), gr = $state(null), seed = $state(0)
  load('debats').then((x) => (d = x)); load('mots').then((x) => (w = x)); load('groupes').then((x) => (gr = x))
  let mot = $derived(app.route.q.mot ?? 'retraites'), input = $state('')
  let hit = $derived(w?.mots.find((m) => m[0] === mot) ?? w?.mots.find((m) => plain(m[0]) === plain(mot)))
  let sug = $derived(input.length > 1 && w ? w.mots.filter((m) => plain(m[0]).startsWith(plain(input))).slice(0, 8) : [])
  let perles = $derived.by(() => { if (!d) return []; const l = d.perles.filter((p) => byId[p[0]]), n = l.length; return Array.from({ length: 6 }, (_, i) => l[(seed * 101 + i * 97 + 13) % n]) })
  // Un mois avec trop peu de mots donnerait une fréquence sans signification.
  const ton = (k) => d.ton.map((t, i) => (w.totm[i] > 20000 ? t[k] : null))
  const pick = (m) => { setQuery({ mot: m }); input = '' }
  let ses = $derived(d ? d.seances.filter((s) => s[1] > 4000).map((s) => ({ d: s[0], r: (1000 * (s[2] + s[4] * 2)) / s[1], s })).sort((a, b) => b.r - a.r).slice(0, 8) : [])
</script>
<div class="head"><h1>{app.roast ? 'Engueulades, tirades et tics' : 'Débats en séance'}</h1><p class="lead">{app.roast ? `${int(app.meta.mots)} mots prononcés. Certains étaient utiles.` : `${int(app.meta.seances)} comptes rendus intégraux analysés, soit ${int(app.meta.mots)} mots prononcés par des députés.`}</p></div>
{#if w && d && gr}
<div class="panel">
  <header><h2>{app.roast ? 'Qui rabâche quoi' : 'Qui parle de quoi'} <Info a="frequence" /></h2><p>Fréquence d'un mot dans la bouche de chaque groupe, pour 100 000 mots prononcés.</p></header>
  <div class="find"><input type="search" bind:value={input} placeholder="Chercher un mot : immigration, nucléaire, dette…" aria-label="Chercher un mot" onkeydown={(e) => e.key === 'Enter' && sug[0] && pick(sug[0][0])} />
    {#each sug.length ? sug.map((s) => s[0]) : ['retraites', 'immigration', 'dette', 'riches', 'climat', 'agriculteurs', 'censure', 'mourir', 'police', 'loup'] as m}<button class={['chip', { on: m === mot }]} onclick={() => pick(m)}>{m}</button>{/each}{#if input.length > 1 && !sug.length}<span class="mut">Ce mot n'est pas parmi les 3 500 plus fréquents.</span>{/if}</div>
  {#if hit}<div class="grid g3" style="margin-top:14px">
    <div><h3 style="margin-bottom:10px">« {hit[0]} » par groupe</h3><Bars rows={ORDER.map((g, k) => ({ g, c: G[g].c, v: w.totg[k] ? (1e5 * hit[1][k]) / w.totg[k] : 0, t: `${int(hit[1][k])} occurrences` }))} f={dec} lab="60px" /></div>
    <div><h3 style="margin-bottom:10px">Dans le temps</h3><Line x={w.mois} fx={month} f={dec} series={[{ n: hit[0], c: 'var(--accent)', v: hit[2].map((c, i) => (w.totm[i] > 20000 ? (1e5 * c) / w.totm[i] : null)) }]} h={230} /></div>
    <div><h3 style="margin-bottom:6px">{app.roast ? 'Les obsédés' : 'Qui le prononce le plus'}</h3><ul class="list">{#each hit[3] as [u, c]}<li class="row"><Dep id={u} photo /><span class="num">{c}</span></li>{/each}</ul></div></div>{/if}
</div>
<div class="grid side" style="margin-top:16px">
  <div class="panel"><header><h2>{app.roast ? 'Météo de l’hémicycle' : 'Tonalité des débats'} <Info a="tonalite" /></h2><p>Mots de chaque registre pour 1 000 mots prononcés. Un comptage de lexique, pas une lecture d'intention : l'ironie lui échappe.</p></header>
    <Line x={d.mois} fx={month} f={dec} h={230} series={[{ n: 'Courtois', c: '#1f7a4d', v: ton('courtois') }, { n: 'Alarmiste', c: '#c98a00', v: ton('alarmiste') }, { n: 'Hostile', c: '#c0392b', v: ton('hostile') }]} /></div>
  <div class="panel"><header><h2>{app.roast ? 'Le venin par clan' : 'Lexique hostile par groupe'} <Info k="host" /></h2><p>Pour 1 000 mots.</p></header><Bars rows={gr.groupes.map((g) => ({ g: g.g, c: G[g.g].c, v: g.lex.hostile }))} f={dec} lab="60px" /></div>
</div>
<section class="sect"><h2>{app.roast ? 'Donneurs de leçons' : "Ceux qui dénoncent l'hémicycle vide"} <Info a="vides" /></h2><p>Prises de parole évoquant l'absence des collègues ou les bancs vides, avec la participation de l'orateur. Médiane de l'Assemblée : {pc(app.meta.med.part)}.</p>
  <div class="cards">{#each d.vides.slice(0, 9) as [u, dt, s, p, j, uid]}<article class="panel"><blockquote>« {s} »</blockquote><div class="row" style="margin-top:10px"><span><Dep id={u} photo /></span><a class="mut" href={url.cr(uid)} target="_blank" rel="noopener">{day(dt)}</a></div><p class="mut">Participe à <b class={{ v3: p < app.meta.med.part, v2: p >= app.meta.med.part }}>{pc(p)}</b> des scrutins{app.roast ? (p < app.meta.med.part ? '. Miroir, mon beau miroir.' : '. Bon, là, c’est légitime.') : `, actif ${pc(j)} des jours`}</p></article>{/each}</div></section>
<section class="sect"><h2>{app.roast ? 'Ils ont fait rire (parfois exprès)' : 'Phrases suivies de rires ou de sourires'}</h2><div class="cards">{#each perles as [u, dt, s, uid]}<article class="panel"><blockquote>« {s} »</blockquote><div class="row" style="margin-top:10px"><Dep id={u} photo /><a class="mut" href={url.cr(uid)} target="_blank" rel="noopener">{day(dt)}</a></div></article>{/each}</div><button class="btn" style="margin-top:12px" onclick={() => seed++}>{app.roast ? 'Une autre tournée' : 'En afficher d’autres'}</button></section>
<section class="sect grid g2">
  <div class="panel"><header><h2>{app.roast ? 'Le bingo parlementaire' : 'Expressions toutes faites'} <Info a="tics" /></h2></header><table><thead><tr><th>Expression</th><th class="r">Total</th><th>Premier utilisateur</th></tr></thead><tbody>{#each d.tics as [t, c, l]}<tr><td>« {t} »</td><td class="r num">{int(c)}</td><td>{#if l[0]}<Dep id={l[0][0]} /> <span class="mut">{l[0][1]}</span>{/if}</td></tr>{/each}</tbody></table></div>
  <div class="grid" style="align-content:start">
    <div class="panel"><header><h2>{app.roast ? 'Les séances où ça a chauffé' : 'Séances les plus agitées'} <Info a="agitees" /></h2><p>Interjections et exclamations rapportées au nombre de mots.</p></header><table><thead><tr><th>Séance</th><th class="r"><Mot k="inter">Interjections</Mot></th><th class="r"><Mot a="exclam">Exclamations</Mot></th><th class="r"><Mot k="rappels">Rappels au règl.</Mot></th></tr></thead><tbody>{#each ses as z}<tr><td>{day(z.d)}</td><td class="r">{z.s[2]}</td><td class="r">{z.s[4]}</td><td class="r">{z.s[6]}</td></tr>{/each}</tbody></table></div>
    <div class="panel"><header><h2>Les mots du mois <Info a="motsmois" /></h2><p>Sur-employés par rapport au reste de la législature.</p></header><ul class="list">{#each Object.entries(d.motsMois).toReversed().slice(0, 14) as [m, l]}<li><b class="num">{month(m)}</b> {#each l.slice(0, 6) as [x]}<button class="chip" onclick={() => { pick(x); scrollTo(0, 0) }}>{x}</button>{/each}</li>{/each}</ul></div></div>
</section>{/if}
<style>.find { display: flex; flex-wrap: wrap; gap: 6px; align-items: center; } .find input { min-width: 290px; } .chip { border: 0; background: var(--sunk); border-radius: 5px; padding: 4px 9px; font-size: .87rem; margin: 1px; } .chip:hover { background: var(--line2); } .chip.on { background: var(--ink); color: #fff; } .cards { display: grid; grid-template-columns: repeat(auto-fill, minmax(330px, 1fr)); gap: 14px; } .cards .panel { padding: 17px 18px; } @media (max-width: 400px) { .cards { grid-template-columns: 1fr; } }</style>
