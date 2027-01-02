<script>
  import { app, setQuery } from '../lib/store.svelte.js'
  import { comptes, etat, CAISSES, PAYS, UNITES, dire, md, usages, origines } from '../lib/budget.js'
  import { pc, dec, int, day, plain } from '../lib/fmt.js'
  import Info from '../ui/Info.svelte'
  import Line from '../ui/Line.svelte'
  import Bars from '../ui/Bars.svelte'
  import Flux from '../ui/Flux.svelte'
  import Postes from '../ui/Postes.svelte'
  import { tip } from '../ui/tip.svelte.js'

  const VUES = [['', 'Vue d’ensemble'], ['depenses', 'Dépenses'], ['recettes', 'Recettes'], ['etat', 'Budget de l’État'], ['niches', 'Niches fiscales'], ['temps', 'Évolution et Europe']]
  let c = $state.raw(null), e = $state.raw(null), cherche = $state('')
  const pret = comptes().then((x) => (c = x))
  let vue = $derived(app.route.parts[1] ?? ''), chemin = $derived(app.route.parts.slice(2))
  let lois = $derived(vue === 'etat' || vue === 'niches')
  $effect(() => { if (lois && !e) etat().then((x) => (e = x)) })
  $effect(() => { app.route.parts; cherche = '' })
  // Rapporter les crédits de l'État aux recettes de toutes les administrations n'aurait pas de sens.
  let possibles = $derived(lois ? ['md', 'pib', 'hab'] : Object.keys(UNITES))
  let u = $derived(possibles.includes(app.route.q.u) ? app.route.q.u : 'md')
  const lien = (...p) => '#/budget' + p.map((x) => '/' + encodeURIComponent(x)).join('') + (app.route.q.u ? `?u=${app.route.q.u}` : '')
  const f = (x) => dire(u, x, c, c.i)
  const evolution = (x, y) => (x > 0 && y != null ? (Math.abs(y / x - 1) < 0.005 ? 'stable' : `${y > x ? '+' : '−'}${dec(Math.abs(100 * (y / x - 1)))} %`) : null)

  // Arbres ramenés à une même forme : { k, n, d, v, c, s, e }.
  let arbre = $derived.by(() => {
    if (!c) return null
    if (vue === 'depenses') {
      const D = c.depenses, un = (k) => ({ k, n: D[k].n, d: D[k].d, v: D[k].s[c.i], c: D[k].c, s: D[k].s, t: D[k].t, u: D[k].u })
      const sous = (p, l) => Object.keys(D).filter((k) => k.length === l && k.startsWith(p)).map(un).sort((a, b) => b.v - a.v)
      return { ...un('TOTAL'), v: c.dep[c.i], s: c.dep, n: 'Toutes les dépenses', e: sous('GF', 4).map((x) => ({ ...x, e: sous(x.k, 6) })) }
    }
    if (vue === 'recettes') return { n: 'Toutes les recettes', v: c.rec[c.i], s: c.rec, c: Object.fromEntries(Object.keys(CAISSES).map((k) => [k, c.recettes.reduce((a, r) => a + r.c[k], 0)])), e: c.recettes.map((r) => ({ ...r, v: r.s[c.i], e: r.e.map((x, i) => ({ k: String(i), n: x.n, s: x.s, v: x.s[c.i] ?? 0 })).sort((a, b) => b.v - a.v) })).sort((a, b) => b.v - a.v) }
    if (lois && e) { const conv = (x) => ({ k: x.k, n: x.n, v: x.v[0], a: x.v, e: x.e?.map(conv) }); return conv(vue === 'etat' ? e.credits : e.niches) }
    return null
  })
  let fil = $derived.by(() => { const l = []; let x = arbre; if (!x) return l; l.push(x); for (const k of chemin) { x = x.e?.find((y) => y.k === k); if (!x) break; l.push(x) } return l })
  let n = $derived(fil.at(-1))
  let rows = $derived(n?.e?.filter((x) => x.v).sort((a, b) => b.v - a.v).map((x) => ({ k: x.k, n: x.n, v: x.v, c: x.c, h: x.e?.length || !lois ? lien(vue, ...fil.slice(1).map((y) => y.k), x.k) : null, x: x.a && evolution(x.a[1], x.a[2]) ? `projet 2026 : ${evolution(x.a[1], x.a[2])} sur 2025` : null })) ?? [])
  // Recherche dans tout l'arbre affiché.
  let trouves = $derived.by(() => {
    const m = plain(cherche).split(' ').filter(Boolean); if (!m.length || !arbre) return null
    const o = [], voir = (x, p) => { for (const y of x.e ?? []) { const q = [...p, y]; if (m.every((z) => plain(y.n).includes(z))) o.push(q); voir(y, q) } }
    voir(arbre, []); return o.sort((a, b) => b.at(-1).v - a.at(-1).v)
  })

  let sel = $derived(c && (c.flux.M[app.route.q.s] || c.flux.F.includes(app.route.q.s) || CAISSES[app.route.q.s]) ? app.route.q.s : '')
  let suite = $state()
  // Sur petit écran, la réponse est loin sous la liste : on y va.
  const choisir = (k) => { const ouvre = k !== sel; setQuery({ s: ouvre ? k : '' }); if (ouvre && matchMedia('(max-width: 760px)').matches) suite?.scrollIntoView({ behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' }) }
  let endettes = $derived(c ? c.flux.K.filter((k) => c.caisses[k].dep > c.caisses[k].rec).map((k) => CAISSES[k].n) : [])
  const nomR = (k) => c.flux.R.find((r) => r.k === k).n
  const euros = (x) => dec(x) + ' €'
  const courte = (s, k) => s.map((x, i) => (x == null || UNITES[k].v(x, c, i) == null ? null : UNITES[k].v(x, c, i)))
  const axe = (k) => (x) => (k === 'md' || k === 'hab' ? int(x) : dec(x))
  const nomUnite = { md: 'milliards d’euros courants', pib: '% du PIB', rec: 'pour 100 € de recettes', dep: 'pour 100 € dépensés', hab: 'euros courants par habitant', reel: '' }
  let solde = $derived(c ? c.dep[c.i] - c.rec[c.i] : 0)

  // Évolution et comparaison européenne.
  let recent = $derived(c ? c.annees.findLastIndex((_, i) => c.dep[i] != null) : 0)
  let bouge = $derived(c ? c.flux.F.map((k) => { const s = c.depenses[k].s, p = (i) => (100 * s[i]) / c.pib[i]; return { k, n: c.depenses[k].n, a: p(0), b: p(c.i), v: p(c.i) - p(0) } }).sort((a, b) => b.v - a.v) : [])
  let maxB = $derived(Math.max(...bouge.map((x) => Math.abs(x.v)), 1))
  let eur = $derived(c ? [['TOTAL', 'Total des dépenses'], ...c.flux.F.map((k) => [k, c.depenses[k].n])].map(([k, nom]) => { const l = c.pays.map((p, i) => ({ p, v: c.depenses[k].u[i] })).filter((x) => x.v != null); const pays = l.filter((x) => x.p !== 'EU27_2020').sort((a, b) => b.v - a.v); return { k, nom, l, max: Math.max(...l.map((x) => x.v)) * 1.06, fr: l.find((x) => x.p === 'FR').v, ue: l.find((x) => x.p === 'EU27_2020')?.v, rang: pays.findIndex((x) => x.p === 'FR') + 1, nb: pays.length } }) : [])
  let reel = $derived(app.route.q.e === 'reel')
  const serieT = (s) => (reel ? s.map((x, i) => (x == null ? null : (x * c.prix[recent]) / c.prix[i])) : courte(s, 'pib'))
</script>

{#snippet legende()}<ul class="leg">{#each Object.entries(CAISSES) as [k, x] (k)}<li {@attach tip({ t: x.n, l: [x.d] })}><i style="background:{x.c}"></i>{x.n}</li>{/each}</ul>{/snippet}

<div class="head"><h1>Où va l'argent public</h1><p class="lead">D'où viennent les recettes, qui les encaisse et à quoi elles servent : État, Sécurité sociale et collectivités réunis.</p></div>

<nav class="vues" aria-label="Rubrique Budget">{#each VUES as [k, t] (k)}<a href={k ? lien(k) : lien()} aria-current={vue === k ? 'page' : undefined} {@attach (el) => { const l = el.parentElement; if (vue === k && l.scrollWidth > l.clientWidth) l.scrollLeft = el.offsetLeft - l.offsetLeft - 40 }}>{t}</a>{/each}</nav>

{#await pret}<p class="att">Chargement des comptes…</p>{:then}
  {#if vue !== 'temps'}
    <div class="unites">
      <span>Afficher en <Info a="unite" /></span>
      <div class="seg" role="group" aria-label="Unité">{#each possibles as k (k)}<button class={{ on: u === k }} aria-pressed={u === k} onclick={() => setQuery({ u: k === 'md' ? '' : k })} {@attach tip({ t: UNITES[k].s, l: [UNITES[k].q] })}>{UNITES[k].s}</button>{/each}</div>
    </div>
  {/if}

  {#if vue === ''}
    <div class="chiffres">
      <div><span>Dépenses <Info a="depublique" /></span><b class="num">{f(c.dep[c.i])}</b></div>
      <div><span>Recettes <Info a="recpublique" /></span><b class="num">{f(c.rec[c.i])}</b></div>
      <div><span>Déficit <Info a="deficit" /></span><b class="num rouge">{f(solde)}</b></div>
      <div><span>Dette, fin {c.an} <Info a="dette" /></span><b class="num">{f(c.dette[c.i])}</b></div>
    </div>
    <section class="panel">
      <header><h2>Du prélèvement à la dépense <Info a="fluxbudget" /></h2><p>Année {c.an}, la dernière dont les dépenses sont détaillées par usage. Choisissez un poste pour suivre son argent.</p></header>
      <Flux {c} {u} {sel} {choisir} />
    </section>
    <section class="panel suite" aria-live="polite" bind:this={suite}>
      {#if !sel}
        <h2>Suivre un impôt</h2>
        <p>À quoi sert la TVA ? Qui finance l'hôpital ? Choisissez un poste ci-dessus, ou partez d'un exemple.</p>
        <p class="ex">{#each ['tva', 'ir', 'cotis', 'emprunt', 'GF09', 'GF07'] as k (k)}<button class="btn" onclick={() => choisir(k)}>{c.depenses[k]?.n ?? nomR(k)}</button>{/each}</p>
      {:else if c.flux.M[sel]}
        {@const r = c.recettes.find((x) => x.k === sel)}
        <header><h2>100 € {sel === 'emprunt' ? 'empruntés' : `de « ${nomR(sel)} »`} financent <Info a="prorata" /></h2><p>{r?.d ?? `Le déficit est couvert par l'emprunt. En déficit en ${c.an} : ${endettes.join(', ')}.`}</p></header>
        <div class="grid g2">
          <Bars rows={usages(c, sel).map((x) => ({ k: c.depenses[x.f].n, v: x.v, h: lien('depenses', x.f) }))} f={euros} lab="min(210px, 46%)" />
          <div><h3>Encaissé par</h3><Bars rows={c.flux.K.map((k) => ({ k: CAISSES[k].n, v: (100 * c.flux.R.find((x) => x.k === sel).c[k]) / c.flux.R.find((x) => x.k === sel).v, c: CAISSES[k].c }))} f={euros} lab="150px" />
            <p class="note">Répartition au prorata, pas un suivi comptable : une fois encaissées, les recettes se mélangent.</p>
            {#if r}<p><a href={lien('recettes', sel)}>Détail et évolution de cette recette</a></p>{/if}</div>
        </div>
      {:else if CAISSES[sel]}
        <header><h2>{CAISSES[sel].n}</h2><p>{CAISSES[sel].d} Recettes : {f(c.caisses[sel].rec)}. Dépenses : {f(c.caisses[sel].dep)}, versements aux autres administrations compris.</p></header>
        <div class="grid g2">
          <div><h3>Ses recettes directes, emprunt compris</h3><Bars rows={c.flux.R.filter((r) => r.c[sel] > 0).map((r) => ({ k: r.n, v: r.c[sel], c: CAISSES[sel].c })).sort((a, b) => b.v - a.v).slice(0, 8)} {f} lab="min(210px, 46%)" /></div>
          <div><h3>Ses dépenses directes</h3><Bars rows={c.flux.F.filter((k) => c.depenses[k].c[sel] > 0.05).map((k) => ({ k: c.depenses[k].n, v: c.depenses[k].c[sel], c: CAISSES[sel].c, h: lien('depenses', k) })).sort((a, b) => b.v - a.v)} {f} lab="min(210px, 46%)" /></div>
        </div>
      {:else}
        <header><h2>100 € de « {c.depenses[sel].n} » viennent de <Info a="prorata" /></h2><p>{c.depenses[sel].d}</p></header>
        <div class="grid g2">
          <Bars rows={origines(c, sel).map((x) => ({ k: x.r.n, v: x.v, h: x.r.k === 'emprunt' ? null : lien('recettes', x.r.k), c: x.r.k === 'emprunt' ? 'var(--accent)' : undefined }))} f={euros} lab="min(210px, 46%)" />
          <div><h3>Dépensé par <Info a="caisse" /></h3><Bars rows={c.flux.K.map((k) => ({ k: CAISSES[k].n, v: c.depenses[sel].c[k], c: CAISSES[k].c }))} {f} lab="150px" />
            <p class="note">Répartition au prorata, pas un suivi comptable : une fois encaissées, les recettes se mélangent.</p>
            <p><a href={lien('depenses', sel)}>Détail de cette dépense</a></p></div>
        </div>
      {/if}
    </section>

  {:else if vue === 'temps'}
    <section class="panel">
      <header><h2>Dépenses et recettes <Info a="evolbudget" /></h2><p>{c.annees[0]}–{c.annees[recent]}, {reel ? `en milliards d'euros de ${c.annees[recent]}, hausse des prix retirée` : 'en part du PIB'}. L'écart entre les deux courbes est le déficit.</p></header>
      <div class="controls"><div class="seg" role="group" aria-label="Unité">{#each [['', '% du PIB'], ['reel', 'Euros constants']] as [k, t] (k)}<button class={{ on: reel === !!k }} aria-pressed={reel === !!k} onclick={() => setQuery({ e: k })}>{t}</button>{/each}</div></div>
      <Line x={c.annees} series={[{ n: 'Dépenses', c: 'var(--accent)', v: serieT(c.dep) }, { n: 'Recettes', c: 'var(--bar)', v: serieT(c.rec) }]} f={reel ? int : (x) => dec(x) + ' %'} h={270} />
    </section>
    <div class="grid g2" style="margin-top:16px">
      <section class="panel"><header><h2>Dette <Info a="dette" /></h2><p>{md(c.dette[recent])} fin {c.annees[recent]}, soit {pc((100 * c.dette[recent]) / c.pib[recent])} du PIB.</p></header>
        <Line x={c.annees} series={[{ n: 'Dette', c: 'var(--accent)', v: serieT(c.dette) }]} f={reel ? int : (x) => int(x) + ' %'} h={230} /></section>
      <section class="panel"><header><h2>Ce qui a pris ou perdu du poids <Info a="pointspib" /></h2><p>Variation entre {c.annees[0]} et {c.an}, en points de PIB.</p></header>
        <div class="div">{#each bouge as b (b.k)}<a href={lien('depenses', b.k)}>{b.n}</a><div class="ax" {@attach tip({ t: b.n, l: [`${c.annees[0]} : ${pc(b.a)} du PIB`, `${c.an} : ${pc(b.b)} du PIB`] })}><i style="{b.v >= 0 ? 'left' : 'right'}:50%;width:{(42 * Math.abs(b.v)) / maxB}%;background:{b.v >= 0 ? 'var(--bar)' : 'var(--abst)'}"></i></div><span>{b.v >= 0 ? '+' : '−'}{dec(Math.abs(b.v))}</span>{/each}</div></section>
    </div>
    <section class="panel" style="margin-top:16px">
      <header><h2>La France et l'Europe <Info a="comparaison" /></h2><p>Dépenses publiques en part du PIB, {c.an}. Chaque ligne a sa propre échelle.</p></header>
      <ul class="leg"><li><i class="fr"></i>France</li><li><i class="ue"></i>Moyenne de l'Union</li><li><i class="au"></i>{eur[0].nb - 1} autres pays</li></ul>
      <div class="scroll"><table class="eu"><thead><tr><th>Dépense</th><th class="pl"></th><th class="r">France</th><th class="r un">Union</th><th class="r">Rang</th></tr></thead><tbody>
        {#each eur as r (r.k)}<tr><td><a href={r.k === 'TOTAL' ? lien('depenses') : lien('depenses', r.k)}>{r.nom}</a></td><td class="pl"><div class="pts">{#each r.l as x (x.p)}<i class={x.p === 'FR' ? 'fr' : x.p === 'EU27_2020' ? 'ue' : 'au'} style="left:{(100 * x.v) / r.max}%" {@attach tip({ t: PAYS[x.p], l: [`${r.nom} : ${pc(x.v)} du PIB`] })}></i>{/each}</div></td><td class="r"><b>{pc(r.fr)}</b></td><td class="r un">{pc(r.ue)}</td><td class="r">{r.rang}<span class="mut"> / {r.nb}</span></td></tr>{/each}
      </tbody></table></div>
      <p class="note">Rang parmi les {eur[0].nb} pays comparés ici, du plus au moins dépensier : {c.pays.filter((p) => p !== 'EU27_2020').map((p) => PAYS[p]).join(', ')}. Un écart reflète souvent une organisation différente, par exemple des retraites ou une assurance santé privées.</p>
    </section>

  {:else if VUES.some(([k]) => k === vue)}
    {#if !n}<p class="att">Chargement…</p>{:else}
      <div class="outils">
        <p class="fil" aria-label="Chemin">{#each fil as x, i (i)}{#if i}<span>›</span>{/if}{#if i < fil.length - 1}<a href={lien(vue, ...fil.slice(1, i + 1).map((y) => y.k))}>{x.n}</a>{:else}<b>{x.n}</b>{/if}{/each}</p>
        <input type="search" bind:value={cherche} placeholder={vue === 'recettes' ? 'tabac, succession…' : vue === 'niches' ? 'emploi à domicile, outre-mer…' : 'prison, crèche, vélo…'} aria-label="Chercher un poste" />
      </div>
      {#if trouves}
        <section class="panel"><header><h2>{int(trouves.length)} poste{trouves.length > 1 ? 's' : ''} trouvé{trouves.length > 1 ? 's' : ''}</h2></header>
          {#if trouves.length}<ul class="list">{#each trouves.slice(0, 40) as p (p.map((y) => y.k).join('/'))}<li class="row"><div><a href={lien(vue, ...p.map((y) => y.k))}>{p.at(-1).n}</a><br /><span class="mut">{p.slice(0, -1).map((y) => y.n).join(' › ')}</span></div><span class="num">{f(p.at(-1).v)}</span></li>{/each}</ul>{#if trouves.length > 40}<p class="note">Les 40 plus gros sont affichés.</p>{/if}{:else}<p>Essayez un autre mot, ou une autre vue : les mots cherchés sont ceux des intitulés officiels.</p>{/if}
        </section>
      {:else}
        <div class="grid side">
          <section class="panel">
            <header><h2>{n.n} {#if fil.length === 1 && lois}<Info a={vue === 'etat' ? 'creditsetat' : 'niches'} />{/if}</h2>{#if n.d}<p>{n.d}</p>{/if}</header>
            <p class="gros"><b class="num">{f(n.v)}</b> <span class="mut">en {c.an}{#if fil.length > 1}, soit {pc((100 * n.v) / fil.at(-2).v)} de « {fil.at(-2).n} »{/if}</span></p>
            {#if rows.length}{#if !lois && rows.some((r) => r.c)}{@render legende()}{/if}<Postes {rows} {f} total={n.v} />
            {:else if n.t}<h3>Sous quelle forme <Info a="naturedep" /></h3><Bars rows={n.t.map(([i, v]) => ({ k: c.natures[i], v })).sort((a, b) => b.v - a.v)} {f} lab="min(240px, 46%)" />
            {:else}<p class="note">{vue === 'recettes' && !n.s.some((x) => x) ? '' : "Le détail publié s'arrête ici."}</p>{/if}
          </section>
          <aside class="grid">
            {#if n.a}
              <section class="panel"><header><h3>D'une année à l'autre <Info a="creditsetat" /></h3></header>
                <Bars rows={[[vue === 'niches' ? 'Estimé 2024' : 'Exécuté 2024', n.a[0]], [vue === 'niches' ? 'Prévu 2025' : 'Voté 2025', n.a[1]], [vue === 'niches' ? 'Prévu 2026' : 'Projet 2026', n.a[2]]].map(([k, v]) => ({ k, v }))} f={md} lab="100px" />
                {#if vue === 'etat' && (n.a[2] == null || fil.length === 1)}<p class="note">Les intérêts de la dette ne figurent pas dans le fichier du projet 2026 : le total 2026 est donc incomplet.</p>{/if}</section>
              {#if fil.length === 1}<section class="panel"><h3>Ce que cette vue compte</h3><p class="note">{#if vue === 'etat'}Crédits de l'État, hors remboursements d'impôts et sans compter deux fois les retraites de ses agents. Le périmètre est donc plus étroit que les « dépenses » de toutes les administrations.{:else}Estimations du ministère de l'Économie. Certaines niches n'ont pas de chiffrage : le total est un ordre de grandeur, et les supprimer ne rapporterait pas forcément autant.{/if}</p>
                <p style="margin-top:10px"><a href="#/scrutins?th={encodeURIComponent('Budget & impôts')}">Les votes des députés sur le budget</a></p></section>{/if}
            {:else}
              {#if n.t && rows.length}<section class="panel"><header><h3>Sous quelle forme <Info a="naturedep" /></h3></header><Bars rows={n.t.map(([i, v]) => ({ k: c.natures[i], v })).sort((a, b) => b.v - a.v)} {f} lab="min(150px, 42%)" /></section>{/if}
              {#if n.c}<section class="panel"><header><h3>{vue === 'recettes' ? 'Encaissé par' : 'Dépensé par'} {#if vue !== 'recettes'}<Info a="caisse" />{/if}</h3></header><Bars rows={Object.keys(CAISSES).map((k) => ({ k: CAISSES[k].n, v: n.c[k], c: CAISSES[k].c }))} {f} lab="130px" />
                {#if fil.length === 2}<p style="margin-top:10px"><a href="{lien()}{app.route.q.u ? '&' : '?'}s={n.k}">{vue === 'recettes' ? 'À quoi sert cet argent' : "D'où vient cet argent"}</a></p>{/if}</section>{/if}
              {#if n.s?.filter((x) => x != null).length > 1}<section class="panel"><header><h3>Évolution <Info a="evolbudget" /></h3><p>En {nomUnite[u]}.</p></header><Line x={c.annees} series={[{ n: n.n, c: 'var(--bar)', v: courte(n.s, u) }]} f={axe(u)} h={170} min={Math.min(0, ...courte(n.s, u))} /></section>{/if}
              {#if n.u}<section class="panel"><header><h3>Ailleurs en Europe <Info a="comparaison" /></h3><p>En % du PIB, {c.an}.</p></header><Bars rows={c.pays.map((p, i) => ({ k: PAYS[p], v: n.u[i], c: p === 'FR' ? 'var(--accent)' : undefined })).filter((x) => x.v != null).sort((a, b) => b.v - a.v)} f={pc} lab="120px" /></section>{/if}
            {/if}
          </aside>
        </div>
      {/if}
    {/if}
  {:else}<p class="att">Cette vue n'existe pas. <a href={lien()}>Revenir à la vue d'ensemble</a>.</p>{/if}
  <p class="src">Sources : Eurostat et <a href="https://www.insee.fr/fr/statistiques/8988845?sommaire=8988934" target="_blank" rel="noopener">Insee</a> (comptes nationaux, publiés au {day(c.maj)}), <a href="https://data.economie.gouv.fr/explore/dataset/plf-2026-budget-vert/" target="_blank" rel="noopener">ministère de l'Économie</a> (crédits et niches fiscales). Les comptes {c.an} peuvent encore être révisés. <a href="#/methode">Méthode et limites</a></p>
{:catch}<p class="att">Les comptes publics n'ont pas pu être chargés. Vérifiez la connexion puis rechargez.</p>{/await}

<style>
  .vues { display: flex; flex-wrap: wrap; gap: 2px 22px; border-bottom: 1px solid var(--page-line); margin-bottom: 16px; } .vues a { padding: 8px 0; text-decoration: none; color: var(--page-ink2); font-size: .95rem; } .vues a:hover { color: var(--page-ink); } .vues a[aria-current] { color: var(--page-ink); font-weight: 650; box-shadow: inset 0 -2px var(--page-link); }
  .unites { display: flex; flex-wrap: wrap; gap: 8px 12px; align-items: center; margin-bottom: 16px; font-size: .87rem; color: var(--page-ink2); }
  .chiffres { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 10px 24px; margin-bottom: 20px; } .chiffres span { color: var(--page-ink2); font-size: .9rem; } .chiffres b { display: block; font-size: clamp(1.35rem, 2.6vw, 2rem); } .rouge { color: var(--page-link); }
  .suite { margin-top: 16px; scroll-margin-top: 62px; display: grid; gap: 12px; } .suite > header { margin: 0; } .suite h3 { margin-bottom: 8px; } .suite .note { margin: 12px 0 6px; } .ex { display: flex; flex-wrap: wrap; gap: 8px; max-width: none; }
  .outils { display: flex; flex-wrap: wrap; gap: 10px 20px; align-items: center; justify-content: space-between; margin-bottom: 12px; } .fil { display: flex; flex-wrap: wrap; gap: 3px 8px; max-width: 90ch; } .fil span { color: var(--page-ink2); } .outils input { width: 260px; }
  .gros { margin-bottom: 14px; } .gros b { font-size: 1.9rem; } .side { align-items: start; } .panel > h3 { margin-bottom: 8px; }
  .leg { display: flex; flex-wrap: wrap; gap: 4px 16px; list-style: none; margin: 0 0 8px; padding: 0; font-size: .85rem; color: var(--ink2); } .leg li { display: flex; align-items: center; gap: 6px; } .leg i { width: 11px; height: 11px; border-radius: 3px; flex: none; }
  .div { display: grid; grid-template-columns: minmax(120px, 210px) minmax(0, 1fr) 42px; gap: 7px 10px; align-items: center; font-size: .87rem; } .div span { text-align: right; } .ax { position: relative; height: 15px; background: linear-gradient(var(--line), var(--line)) center / 1px 100% no-repeat; } .ax i { position: absolute; top: 1px; height: 13px; min-width: 2px; }
  .eu td { vertical-align: middle; } .pl { width: 50%; min-width: 190px; } .pts { position: relative; height: 18px; background: linear-gradient(var(--line), var(--line)) center / 100% 1px no-repeat; }
  i.au, i.fr, i.ue { border-radius: 50%; } i.au { background: #9aa5b8; } i.fr { background: var(--accent); } i.ue { background: var(--ink); border-radius: 1px; }
  .pts i { position: absolute; top: 50%; width: 9px; height: 9px; transform: translate(-50%, -50%); box-shadow: 0 0 0 1.5px var(--surface); } .pts i.fr { width: 13px; height: 13px; z-index: 2; } .pts i.ue { width: 4px; height: 16px; z-index: 1; } .leg i.ue { width: 4px; height: 14px; }
  .att { padding: 40px 0; color: var(--page-ink2); } .src { margin-top: 20px; font-size: .85rem; color: var(--page-ink2); max-width: 110ch; }
  @media (max-width: 760px) { .chiffres { grid-template-columns: repeat(2, minmax(0, 1fr)); } .outils input { width: 100%; } .vues { flex-wrap: nowrap; overflow-x: auto; } .vues a { white-space: nowrap; } .seg button { padding: 5px 8px; } .eu .pl { width: auto; min-width: 84px; } .eu .un { display: none; } .eu .r { white-space: nowrap; } .eu th, .eu td { padding-left: 4px; padding-right: 4px; } }
</style>
