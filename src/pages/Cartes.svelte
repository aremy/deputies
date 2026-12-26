<script>
  import { app, G, ORDER, setQuery } from '../lib/store.svelte.js'
  import { M, aide } from '../lib/metrics.js'
  import { K, FAMS, SENS, vivier, def } from '../lib/classements.js'
  import { analyser, VERDICTS, force } from '../lib/correlations.js'
  import { carte, NIVEAUX, BANDES, valeurs, zones, classes, dominant, metropole, moyenne, cartable } from '../lib/geo.js'
  import { plain } from '../lib/fmt.js'
  import France from '../ui/France.svelte'
  import Nuage from '../ui/Nuage.svelte'
  import Bars from '../ui/Bars.svelte'
  import Dep from '../ui/Dep.svelte'
  import Gr from '../ui/Gr.svelte'
  import Info from '../ui/Info.svelte'
  import Mot from '../ui/Mot.svelte'
  let geo = $state.raw(null), err = $state(false); carte().then((c) => (geo = c)).catch(() => (err = true))
  let q = $derived(app.route.q), arg = $derived(app.route.parts[1]), couleur = $derived(arg === 'groupe'), k = $derived(cartable(arg) ? arg : 'part')
  let n = $derived(NIVEAUX[q.n] ? q.n : 'dep'), ecart = $derived(q.e === '1' && !couleur), role = $derived(q.role === '1'), sel = $derived(q.z ?? null), nom = $derived(NIVEAUX[n][2])
  let pool = $derived(vivier({ role })), val = $derived(valeurs(pool, k, ecart)), l = $derived(zones(n, val)), par = $derived(Object.fromEntries(l.map((z) => [z.id, z])))
  let cl = $derived(classes(l.map((z) => z.v), ecart)), m = $derived(def(k))
  // Un écart de pourcentages se lit en points.
  const f = $derived((v) => (v == null ? 'n.d.' : ecart ? (v > 0 ? '+' : v < 0 ? '−' : '') + m.f(Math.abs(v)).replace('%', 'pts') : m.f(v)))
  const s = (x) => (x > 1 ? 's' : '')
  const fond = $derived((id) => { const z = par[id]; if (!z) return null; if (couleur) { const g = dominant(z.deps); return g ? G[g].c : '#a9b2c1' } return cl.couleurs[cl.de(z.v)] ?? null })
  const bulle = $derived((id) => {
    const z = par[id]; if (!z) return { t: 'Siège vacant', l: ['Aucun député en exercice dans cette circonscription.'] }
    if (couleur) return { t: z.nom, l: n === 'circo' ? [`${z.deps[0].n} (${z.deps[0].g})`] : compte(z.deps).map(([g, c]) => `${G[g].n} : ${c}`) }
    const qui = n === 'circo' ? `${z.deps[0].n} (${z.deps[0].g})` : `Moyenne de ${z.n} député${s(z.n)}`
    return { t: z.nom, l: z.v == null ? [n === 'circo' ? qui : 'Aucun député comparable', 'Non classé : mandat trop court, présidence ou données insuffisantes.'] : [qui, `${m.s} : ${f(z.v)}`, `Rang ${z.rg} sur ${nb}`] }
  })
  let nb = $derived(l.filter((z) => z.v != null).length)
  const compte = (d) => ORDER.map((g) => [g, d.filter((x) => x.g === g).length]).filter((x) => x[1]).sort((a, b) => b[1] - a[1])
  let choisie = $derived(sel ? par[sel] : null)
  const choisir = (id) => setQuery({ z: id === sel ? '' : id })
  const aller = (x) => { const p = new URLSearchParams(q).toString(); location.hash = `/cartes/${x}${p ? '?' + p : ''}` }
  const liste = (fam) => Object.keys(K).filter((x) => K[x].fam === fam && cartable(x))
  const VIGNETTES = Object.keys(K).filter((x) => K[x].star && cartable(x))
  let mini = $derived(geo ? VIGNETTES.map((x) => { const z = zones('dep', valeurs(vivier(), x)), c = classes(z.map((y) => y.v)), o = Object.fromEntries(z.map((y) => [y.id, c.couleurs[c.de(y.v)]])); return [x, (id) => o[id] ?? null] }) : [])

  // Éloignement : moyennes par bande, puis lien statistique en métropole.
  let brut = $derived(valeurs(pool, k)), bandes = $derived.by(() => {
    if (!geo) return []
    const reste = new Set(pool.filter((x) => brut.has(x.id)))
    return BANDES.map(([t, ok]) => { const d = [...reste].filter(ok); d.forEach((x) => reste.delete(x)); return { k: t, v: moyenne(d.map((x) => brut.get(x.id))), t: { t, l: [`Moyenne de ${d.length} député${s(d.length)}`] }, n: d.length } }).filter((b) => b.n)
  })
  let loin = $derived(bandes.find((b) => b.k === 'Outre-mer')), pres = $derived(moyenne(pool.filter((x) => brut.has(x.id) && metropole(x)).map((x) => brut.get(x.id))))
  let lien = $derived(geo && k !== 'dist' ? analyser(pool.filter(metropole), 'dist', k) : null)
  const PHRASE = {
    hasard: () => 'En métropole, la distance à Paris n’a pas d’effet visible.', cache: () => 'En métropole, le lien avec la distance ne se voit qu’entre députés d’un même groupe.',
    groupe: (r) => `En métropole, la valeur ${r > 0 ? 'monte' : 'baisse'} avec la distance, mais surtout parce que les groupes ne sont pas élus aux mêmes endroits.`,
    inverse: () => 'En métropole, le lien avec la distance s’inverse à groupe égal : ne pas s’y fier.',
    tient: (r) => `En métropole, la valeur ${r > 0 ? 'monte' : 'baisse'} avec la distance, y compris entre députés d’un même groupe.`, meme: (r) => `En métropole, la valeur ${r > 0 ? 'monte' : 'baisse'} avec la distance.`,
  }
  const sg = (v) => (v > 0 ? '+' : v < 0 ? '−' : '') + Math.abs(v).toFixed(2).replace('.', ',')
  let tout = $state(false), cherche = $state(''), lignes = $derived(l.filter((z) => z.v != null && (!cherche || plain(z.nom + ' ' + z.deps.map((x) => x.n).join(' ')).includes(plain(cherche)))))
  const EC = { t: 'Écart au groupe', l: ['Différence entre un député et la médiane de son groupe politique, puis moyenne par zone. Zéro : comme ses collègues.'], w: 'Les groupes ne sont pas élus aux mêmes endroits. Sans cette correction, une carte montre souvent où sont élus les groupes, pas un effet du territoire.' }
</script>
<div class="head"><h1>Cartes de France</h1><p class="lead">Chaque statistique, là où les députés sont élus. Choisissez un indicateur, puis touchez une zone pour voir ses députés.</p></div>
<div class="controls">
  <label>Indicateur <select value={couleur ? 'groupe' : k} onchange={(e) => aller(e.target.value)}><option value="groupe">Groupe politique</option>{#each FAMS as fam}<optgroup label={fam}>{#each liste(fam) as x}<option value={x}>{def(x).s}</option>{/each}</optgroup>{/each}</select></label>{#if !couleur}<Info c={aide(k)} />{/if}
  <div class="seg" role="group" aria-label="Découpage">{#each Object.entries(NIVEAUX) as [x, [, t]]}<button class={{ on: n === x }} aria-pressed={n === x} onclick={() => setQuery({ n: x, z: '' })}>{t}</button>{/each}</div>
  {#if !couleur}<div class="seg" role="group" aria-label="Valeur affichée"><button class={{ on: !ecart }} aria-pressed={!ecart} onclick={() => setQuery({ e: '' })}>Valeur</button><button class={{ on: ecart }} aria-pressed={ecart} onclick={() => setQuery({ e: '1' })}>Écart au groupe</button></div><Info c={EC} />
  <label><input type="checkbox" checked={role} onchange={(e) => setQuery({ role: e.target.checked ? '1' : '' })} /> Inclure les présidents et ex-ministres</label>{/if}
</div>
{#if err}<p class="panel">La carte n'a pas pu être chargée. Vérifiez la connexion puis rechargez.</p>
{:else if geo}
<div class="grid carte">
  <div class="panel"><header><h2>{couleur ? 'Groupe politique' : m.s}</h2><p>{couleur ? (n === 'circo' ? 'Groupe du député de chaque circonscription.' : `Groupe qui a le plus de députés dans chaque ${nom}.`) : ecart ? EC.l[0] : n === 'circo' ? m.d : `${m.d} Moyenne des députés de chaque ${nom}.`}</p></header>
    <div class="fr"><France {geo} niveau={n} {fond} aide={bulle} {choisir} {sel} label="{couleur ? 'Groupe politique' : m.s} par {nom}. Les mêmes valeurs figurent dans le tableau plus bas." /></div></div>
  <div class="grid cote">
    <div class="panel leg"><h3>Légende</h3>
      {#if couleur}<ul>{#each compte(app.deps.filter((x) => x.actif)) as [g, c]}<li><i style="background:{G[g].c}"></i>{G[g].n}<span>{c}</span></li>{/each}{#if n !== 'circo'}<li><i style="background:#a9b2c1"></i>Égalité entre groupes</li>{/if}</ul>
      {:else}<ul>{#each cl.bornes.toReversed() as b}{#if b.n}<li><i style="background:{b.c}"></i>{f(b.a) === f(b.b) ? f(b.a) : `${f(b.a)} à ${f(b.b)}`}<span>{b.n}</span></li>{/if}{/each}<li><i class="ha"></i>Non classé ou siège vacant</li></ul>
        <p class="note">À droite, le nombre de {nom}s. {ecart ? 'Bleu : au-dessus de son groupe. Orange : en dessous.' : SENS[K[k].ty].d}</p>{/if}</div>
    <div class="panel"><label class="ch"><h3>Zone choisie</h3><select value={sel ?? ''} onchange={(e) => setQuery({ z: e.target.value })}><option value="">Aucune</option>{#each l.toSorted((a, b) => a.nom.localeCompare(b.nom, 'fr', { numeric: true })) as z}<option value={z.id}>{z.nom}</option>{/each}</select></label>
      {#if choisie}{#if !couleur}<p class="gros"><b class="num">{f(choisie.v)}</b> {choisie.rg ? `rang ${choisie.rg} sur ${nb}` : 'non classé'}</p>{/if}
        <ul class="list dl">{#each choisie.deps.toSorted((a, b) => (val.get(b.id) ?? -1e9) - (val.get(a.id) ?? -1e9)) as x (x.id)}<li class="row"><Dep id={x.id} />{#if !couleur}<span class="num">{f(val.get(x.id))}</span>{/if}</li>{/each}</ul>
      {:else if couleur}<p class="note">Touchez une zone sur la carte pour voir ses députés.</p>
      {:else}<p class="note">Touchez une zone sur la carte, ou partez des extrêmes :</p>
        {#each [['Les plus élevés', l.filter((z) => z.v != null).slice(0, 4)], ['Les plus bas', l.filter((z) => z.v != null).slice(-4).toReversed()]] as [t, r]}<h4>{t}</h4><ul class="list">{#each r as z (z.id)}<li class="row"><button class="lien" onclick={() => choisir(z.id)}>{z.nom}{#if n !== 'circo'}&nbsp;<span class="mut">({z.n} député{s(z.n)})</span>{/if}</button><span class="num">{f(z.v)}</span></li>{/each}</ul>{/each}{/if}</div>
  </div>
</div>

{#if !couleur && lien}
<section class="sect"><h2>Loin de Paris, est-ce différent ?</h2><p>{PHRASE[lien.v](lien.r)}{#if loin} En outre-mer, la moyenne est de {m.f(loin.v)}, contre {m.f(pres)} en métropole.{/if}</p>
  <div class="grid side inv">
    <div class="panel"><header><h3>{m.s} selon l'éloignement <Info k={k} /></h3><p>Moyenne des députés, selon la distance entre Paris et leur circonscription.</p></header><Bars rows={bandes} f={m.f} lab="150px" />
      <dl><dt>Lien avec la distance</dt><dd class="num">{sg(lien.r)}</dd><dt>À groupe égal</dt><dd class="num">{sg(lien.rg)}</dd></dl>
      <p class="note">Lien {force(lien.r)}, métropole seule, hors non-inscrits. 0 : aucun lien, +1 ou −1 : lien parfait. {VERDICTS[lien.v][1]} Pour l'outre-mer, la durée et le coût du trajet peuvent jouer, mais ces données ne le prouvent pas.</p></div>
    <div class="panel"><header><h3>Chaque député de métropole</h3></header><Nuage pts={lien.pts} a="dist" b={k} /></div>
  </div></section>
{/if}

<section class="sect"><h2>D'un coup d'œil</h2><p>Les indicateurs phares, en moyenne par département. Plus c'est foncé, plus la valeur est élevée.</p>
  <div class="vig">{#each mini as [x, fd] (x)}<button class={['panel', { on: x === k && !couleur }]} onclick={() => { aller(x); scrollTo({ top: 0 }) }}><b>{def(x).s}</b><France {geo} mini fond={fd} label="{def(x).s} par département" /></button>{/each}</div></section>

{#if !couleur}<section class="sect"><h2>Toutes les valeurs</h2>
  <div class="panel"><div class="controls"><input type="search" bind:value={cherche} placeholder="Trouver un lieu ou un député" aria-label="Trouver un lieu ou un député" /><span class="mut">{lignes.length} {nom}s</span></div>
    <div class="scroll"><table><thead><tr><th class="r">Rang</th><th>{nom[0].toUpperCase() + nom.slice(1)}</th><th>{n === 'circo' ? 'Député' : ''}</th><th class="r">{#if n !== 'circo'}<Mot c={{ t: 'Députés comptés', l: ['Députés en exercice ayant siégé pour au moins 1 000 scrutins, hors présidents et anciens ministres sauf demande.'], w: 'Avec un ou deux députés, une moyenne décrit des personnes, pas un territoire.' }}>Députés comptés</Mot>{/if}</th><th class="r"><Mot k={k}>{m.s}</Mot></th></tr></thead>
      <tbody>{#each tout || cherche ? lignes : lignes.slice(0, 15) as z (z.id)}<tr class={{ act: z.id === sel }}><td class="r mut">{z.rg}</td><td><button class="lien" onclick={() => { if (z.id !== sel) choisir(z.id); scrollTo({ top: 0 }) }}>{z.nom}</button></td><td>{#if n === 'circo'}<Dep id={z.deps[0].id} />{/if}</td><td class="r">{n === 'circo' ? '' : z.n}</td><td class="r num">{f(z.v)}</td></tr>{/each}</tbody></table></div>
    {#if !tout && !cherche && lignes.length > 15}<button class="btn" style="margin-top:12px" onclick={() => (tout = true)}>Afficher les {lignes.length}</button>{/if}</div></section>{/if}
<p class="note bas">Contours : ministère de l'Intérieur, data.gouv.fr (Licence Ouverte), simplifiés. Les couleurs partagent les zones en cinq parts à peu près égales. Une grande zone peu peuplée attire l'œil : chaque circonscription compte pourtant pour un seul député.</p>
{:else}<p class="note">Chargement de la carte…</p>{/if}
<style>
  .carte { grid-template-columns: minmax(0, 1fr) 350px; align-items: start; } .fr { max-width: 720px; margin: 0 auto; } .cote { align-content: start; } .inv { grid-template-columns: minmax(0, 1fr) minmax(0, 1.4fr); }
  .leg ul { list-style: none; margin: 10px 0; padding: 0; display: grid; gap: 5px; font-size: .9rem; } .leg li { display: flex; gap: 9px; align-items: center; } .leg li span { margin-left: auto; color: var(--ink2); } .leg i { width: 22px; height: 14px; border-radius: 3px; flex: none; } .ha { background: repeating-linear-gradient(45deg, #eef1f5 0 3px, #c3cbd8 3px 5px); }
  .ch { display: grid; grid-template-columns: minmax(0, 1fr); gap: 8px; } .ch select { width: 100%; } .ch + .note { margin-top: 8px; } .gros { margin-top: 12px; color: var(--ink2); } .gros b { font-size: 1.8rem; color: var(--ink); margin-right: 6px; } h4 { margin: 14px 0 0; font: 600 .85rem var(--text); color: var(--ink2); } .dl { max-height: 420px; overflow-y: auto; font-size: .9rem; }
  .lien { border: 0; background: none; padding: 0; text-align: left; text-decoration: underline; text-decoration-color: color-mix(in srgb, currentColor 35%, transparent); text-underline-offset: 3px; font-size: .9rem; } .lien:hover { text-decoration-color: currentColor; }
  dl { display: grid; grid-template-columns: 1fr auto; gap: 4px 10px; margin: 18px 0 10px; } dt { color: var(--ink2); } dd { margin: 0; }
  .vig { display: grid; grid-template-columns: repeat(auto-fill, minmax(185px, 1fr)); gap: 12px; } .vig button { border: 2px solid transparent; padding: 12px; text-align: left; display: grid; gap: 8px; align-content: space-between; } .vig button:hover { border-color: var(--line); } .vig button.on { border-color: var(--accent); } .vig b { font-size: .9rem; }
  tr.act { background: var(--sunk); } .bas { margin-top: 26px; color: var(--page-ink2); }
  @media (max-width: 960px) { .carte, .inv { grid-template-columns: minmax(0, 1fr); } } @media (max-width: 560px) { .vig { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
</style>
