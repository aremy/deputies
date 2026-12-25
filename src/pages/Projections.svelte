<script>
  import Info from '../ui/Info.svelte'
  import { app, G, ORDER, load } from '../lib/store.svelte.js'
  import { pc, int, month, dec } from '../lib/fmt.js'
  import Gr from '../ui/Gr.svelte'
  import Bars from '../ui/Bars.svelte'
  const gs = ORDER.filter((g) => g !== 'NI')
  let d = $state(null), aut = $state('GOUV'), kk = $state('ensemble'), th = $state(''), pos = $state({}), mode = $state('ensemble')
  load('projections').then((x) => (d = x))
  let row = $derived(d && ((th && d.fine[`${aut}|${kk}|${th}`]) || d.table[`${aut}|${kk}`]))
  $effect(() => { if (row) pos = Object.fromEntries(gs.map((g, i) => [g, row.p[i].indexOf(Math.max(...row.p[i])) + 2])) })
  $effect(() => { mode = kk === 'ensemble' ? 'ensemble' : 'courant' })
  // Tirages : on rejoue la présence et la discipline réelles d'anciens scrutins (tous les groupes d'un même jour ensemble, donc corrélés).
  let sim = $derived.by(() => {
    if (!d || !Object.keys(pos).length) return null
    const out = d.tirages[mode].map((t) => { let p = 0, c = 0, a = 0; gs.forEach((g, i) => { const v = (d.sieges[i] * t[i][0]) / 100, l = v * t[i][1] / 100, r = v - l; if (pos[g] === 2) { p += l; c += r * .6; a += r * .4 } else if (pos[g] === 3) { c += l; p += r * .6; a += r * .4 } else { a += l; p += r / 2; c += r / 2 } }); return { p, c, a, m: p - c } }).sort((x, y) => x.m - y.m)
    const n = out.length, q = (f) => out[Math.floor(f * (n - 1))]
    return { win: (100 * out.filter((o) => o.m > 0).length) / n, med: q(.5), lo: q(.1).m, hi: q(.9).m, out }
  })
  let bins = $derived.by(() => { if (!sim) return []; const a = Math.min(...sim.out.map((o) => o.m), -10), b = Math.max(...sim.out.map((o) => o.m), 10), N = 36, s = (b - a) / N, h = Array.from({ length: N }, (_, i) => ({ x: a + i * s, x1: a + (i + 1) * s, n: 0 })); sim.out.forEach((o) => h[Math.min(N - 1, Math.floor((o.m - a) / s))].n++); return h })
  const names = { 2: 'Pour', 3: 'Contre', 4: 'Abst.' }
</script>
<div class="head"><h1>{app.roast ? 'La boule de cristal' : 'Projections'}</h1><p class="lead">{app.roast ? 'Le passé ne prédit pas l’avenir, mais à l’Assemblée il se répète avec une fidélité touchante.' : "Que se passerait-il si les groupes votaient comme d'habitude ? Un simulateur fondé sur les votes passés. Il décrit des habitudes, il ne prédit pas une décision politique."}</p></div>
{#if d}
<div class="grid side">
  <div class="panel"><header><h2>{app.roast ? 'Bricolez votre majorité' : 'Simulateur de majorité'} <Info a="simulateur" /></h2><p>Choisissez un type de texte pour pré-remplir les positions habituelles, puis modifiez-les.</p></header>
    <div class="controls"><label>Déposé par <select bind:value={aut}><option value="GOUV">le Gouvernement</option>{#each ORDER.filter((g) => d.table[`${g}|amendement`] || d.table[`${g}|ensemble`]) as g}<option value={g}>{G[g].n}</option>{/each}</select></label><label>Vote sur <select bind:value={kk}><option value="amendement">un amendement</option><option value="article">un article</option><option value="ensemble">l'ensemble du texte</option></select></label><label>Thème <select bind:value={th}><option value="">Tous</option>{#each d.themes as t}<option disabled={!d.fine[`${aut}|${kk}|${t}`]}>{t}</option>{/each}</select></label></div>
    {#if !row}<p class="note">Trop peu de votes passés pour ce cas. Les positions affichées sont celles du choix précédent.</p>{:else}<p class="note" style="margin-bottom:10px">D'après {int(row.n)} scrutins comparables.</p>{/if}
    <table><tbody>{#each gs as g, i}<tr><td style="width:74px"><Gr {g} /></td><td class="mut si">{d.sieges[i]} sièges</td><td><div class="seg" style="flex-wrap:nowrap">{#each [2, 3, 4] as v}<button class={[`p${v}`, { on: pos[g] === v }]} aria-pressed={pos[g] === v} onclick={() => (pos = { ...pos, [g]: v })}>{names[v]}</button>{/each}</div></td><td class="mut r">{#if row}habitude : {names[row.p[i].indexOf(Math.max(...row.p[i])) + 2].toLowerCase()} {Math.round(100 * Math.max(...row.p[i]))} %{/if}</td></tr>{/each}</tbody></table></div>
  <div class="grid" style="align-content:start">{#if sim}
    <div class="panel"><header><h2>{sim.win >= 50 ? 'Plutôt adopté' : 'Plutôt rejeté'}</h2></header>
      <p><b class="num" style="font-size:2.6rem;color:var(--accent)">{Math.round(sim.win)} %</b> des simulations aboutissent à une adoption.</p>
      <p style="margin:6px 0 12px">Résultat médian : {int(sim.med.p)} pour, {int(sim.med.c)} contre, {int(sim.med.a)} abstentions.</p>
      <svg viewBox="0 0 360 130" role="img" aria-label="Répartition des écarts de voix simulés">{#each bins as b, i}{const h = $derived((b.n / Math.max(...bins.map((z) => z.n))) * 92)}<rect x={i * 10 + 1} y={100 - h} width="8" height={h} rx="2" fill={b.x + b.x1 >= 0 ? '#1f7a4d' : '#c0392b'} />{/each}<line x1={(360 * (0 - bins[0].x)) / (bins.at(-1).x1 - bins[0].x)} x2={(360 * (0 - bins[0].x)) / (bins.at(-1).x1 - bins[0].x)} y1="0" y2="104" /><text x="0" y="122">{int(bins[0].x)} voix</text><text x="360" y="122" text-anchor="end">+{int(bins.at(-1).x1)} voix</text></svg>
      <p class="note">Écart pour moins contre. Huit simulations sur dix tombent entre {sim.lo > 0 ? '+' : ''}{int(sim.lo)} et {sim.hi > 0 ? '+' : ''}{int(sim.hi)} voix. La présence et la discipline sont rejouées à partir de {d.tirages[mode].length} vrais scrutins {mode === 'ensemble' ? "solennels ou sur l'ensemble d'un texte" : 'courants'}.</p></div>
    <div class="panel"><header><h3>Fiabilité vérifiée à l'aveugle <Info a="aveugle" /></h3><p>Sur {int(d.global.nres)} scrutins des mois {month(d.test[0])} à {month(d.test.at(-1))}, en n'apprenant que sur les mois précédents.</p></header>
      <p><b class="num">{pc(d.global.ok)}</b> des positions de groupe bien anticipées, contre {pc(d.global.base)} en répondant toujours la position la plus fréquente du groupe.</p><p style="margin-top:6px"><b class="num">{pc(d.global.res)}</b> des résultats bien anticipés, contre {pc(d.global.resbase)} en annonçant toujours l'issue la plus fréquente.</p></div>{/if}</div>
</div>
<div class="grid g2" style="margin-top:16px">
  <div class="panel"><header><h2>{app.roast ? 'Les plus prévisibles' : 'Prévisibilité par groupe'} <Info a="previsibilite" /></h2><p>Part des positions bien anticipées sur la période test.</p></header><Bars rows={d.scores.toSorted((a, b) => b.ok - a.ok).map((s) => ({ g: s.g, c: G[s.g].c, v: s.ok, t: { t: G[s.g].n, l: [`Modèle : ${pc(s.ok)}`, `Réponse constante : ${pc(s.base)}`, `${int(s.n)} positions testées`] } }))} f={pc} max={100} lab="60px" /></div>
  <div class="panel"><header><h2>Le modèle sait-il quand il doute ? <Info a="confiance" /></h2><p>Quand il annonce une confiance donnée, à quelle fréquence a-t-il raison ?</p></header><table><thead><tr><th>Confiance annoncée</th><th class="r">Exact</th><th class="r">Cas</th></tr></thead><tbody>{#each d.calib as [c, v, n]}<tr><td>{c} à {c + 10} %</td><td class="r num">{pc(v)}</td><td class="r mut">{int(n)}</td></tr>{/each}</tbody></table></div></div>{/if}
<style>.seg .p2.on { background: var(--pour); } .seg .p3.on { background: var(--contre); } .seg .p4.on { background: #8f6200; } svg { width: 100%; } line { stroke: var(--ink); stroke-dasharray: 5 4; } text { font-size: 11px; fill: var(--ink2); } td { padding: 4px 8px; } @media (max-width: 640px) { .si { display: none; } td { padding: 4px 3px; } }</style>
