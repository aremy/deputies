<script>
  import Info from '../ui/Info.svelte'
  import { A } from '../lib/aide.js'
  import { tip } from '../ui/tip.svelte.js'
  import { app, G, ORDER, load, setQuery } from '../lib/store.svelte.js'
  import { plain, eur, int, day } from '../lib/fmt.js'
  import Gr from '../ui/Gr.svelte'
  import Bars from '../ui/Bars.svelte'
  let d = $state(null), n = $state(50), gr = $state(null), sel = $state(null); load('hatvp').then((x) => { d = x; sel = x.cote[0]?.[0] }); load('groupes').then((x) => (gr = x))
  let q = $derived(app.route.q), tri = $derived(+(q.tri ?? 4))
  const AI = { 4: 'participations', 5: 'lignes', 7: 'revenus', 9: 'mandats', 10: 'dirigeantes', 12: 'benevolat', 15: 'cotees' }
  const cols = [[4, 'Participations', eur], [5, 'Lignes', int], [7, 'Revenus annexes', eur], [9, 'Mandats électifs', int], [10, 'Fonctions dirigeantes', int], [12, 'Bénévolat', int], [15, 'Sociétés cotées', int]]
  let rows = $derived(d ? d.parl.filter((r) => (!q.ch || r[3] === q.ch) && (!q.g || r[2] === q.g) && plain(`${r[1]} ${r[6] ?? ''}`).includes(plain(q.q ?? ''))).toSorted((a, b) => b[tri] - a[tri]) : [])
  const href = (id) => (id[0] === 'S' ? `#/senateur/${id.slice(1)}` : `#/depute/${id}`)
  let sg = $derived(d ? [...new Set(d.parl.filter((r) => r[3] === 'S').map((r) => r[2]))].sort() : [])
</script>
<div class="head"><h1>{app.roast ? 'Le portefeuille du Parlement' : "Intérêts déclarés"}</h1><p class="lead">{app.roast ? 'Ils votent le budget de la France. Voici un aperçu du leur.' : "Déclarations d'intérêts et d'activités des députés et sénateurs, publiées par la HATVP."}</p></div>
{#if d}
<div class="grid g2">
  <div class="panel"><header><h2>{app.roast ? 'Leurs placements préférés' : 'Sociétés cotées les plus détenues'} <Info a="cotees" /></h2><p>Nombre de parlementaires déclarant une participation. Cliquez sur un nom.</p></header>
    <div class="co">{#each d.cote.slice(0, 14) as [c, l]}<button class={{ on: sel === c }} onclick={() => (sel = c)}><span>{c}</span><i style="width:{(100 * l.length) / d.cote[0][1].length}%"></i><b>{l.length}</b></button>{/each}</div></div>
  <div class="grid" style="align-content:start">
    <div class="panel"><header><h3>Déclarent détenir des titres {sel}</h3></header><p class="who">{#each d.cote.find((c) => c[0] === sel)?.[1] ?? [] as [u, nm, g]}<span><a href={href(u)}>{nm}</a> {#if G[g]}<Gr {g} />{:else}<small class="mut">Sénat, {g}</small>{/if}</span>{/each}</p></div>
    {#if gr}<div class="panel"><header><h3>{app.roast ? 'Actionnaires par clan' : 'Part des députés déclarant au moins une participation'}</h3></header><Bars rows={gr.groupes.filter((g) => g.nhat).map((g) => ({ g: g.g, c: G[g.g].c, v: (100 * g.actionnaires) / g.nhat, t: `${g.actionnaires} sur ${g.nhat} déclarations lisibles` }))} f={(v) => Math.round(v) + ' %'} max={100} lab="60px" /></div>{/if}</div>
</div>
<section class="sect"><h2>{app.roast ? 'Le grand déballage' : 'Toutes les déclarations'}</h2><p>Montants tels que saisis par les intéressés. Une valeur surprenante peut être une erreur de saisie, une société familiale, ou l'outil de travail.</p>
  <div class="controls"><input type="search" value={q.q ?? ''} oninput={(e) => setQuery({ q: e.target.value })} placeholder="Nom ou société" aria-label="Filtrer" /><select value={q.ch ?? ''} onchange={(e) => setQuery({ ch: e.target.value, g: '' })} aria-label="Chambre"><option value="">Députés et sénateurs</option><option value="D">Députés</option><option value="S">Sénateurs</option></select><select value={q.g ?? ''} onchange={(e) => setQuery({ g: e.target.value })} aria-label="Groupe"><option value="">Tous les groupes</option>{#each q.ch === 'S' ? sg : ORDER as g}<option>{g}</option>{/each}</select><span style="color:var(--page-ink2)">{rows.length} déclarations</span></div>
  <div class="panel flat"><div class="scroll"><table><thead><tr><th>Parlementaire</th><th>Principale participation</th>{#each cols as [k, l]}<th class="r"><button class={{ act: tri === k }} onclick={() => setQuery({ tri: k })} {@attach tip(A[AI[k]])}>{l}{tri === k ? ' ↓' : ''}</button></th>{/each}<th>Déposée</th></tr></thead><tbody>{#each rows.slice(0, n) as r (r[0])}<tr><td style="white-space:nowrap"><a href={href(r[0])}>{r[1]}</a> {#if G[r[2]] && r[3] === 'D'}<Gr g={r[2]} />{:else}<span class="mut">Sénat, {r[2]}</span>{/if}</td><td class="mut">{r[6] ?? ''}</td>{#each cols as [k, , f]}<td class="r">{r[k] ? f(r[k]) : '0'}{k === 7 && r[8] ? ` (${r[8]})` : ''}</td>{/each}<td class="mut" style="white-space:nowrap">{day(r[14])}</td></tr>{/each}</tbody></table></div>{#if rows.length > n}<button class="more" onclick={() => (n += 100)}>Afficher la suite</button>{/if}</div>
  <p style="font-size:.85rem;margin-top:10px">Les déclarations de patrimoine des parlementaires ne sont consultables qu'en préfecture et leur divulgation est interdite : elles ne figurent pas ici. Les informations sur les conjoints et les noms des collaborateurs sont volontairement écartées.</p></section>{/if}
<style>.co { display: grid; gap: 2px; } .co button { display: grid; grid-template-columns: 150px 1fr auto; gap: 8px; align-items: center; border: 0; background: none; padding: 4px 8px; text-align: left; border-radius: 5px; font-size: .88rem; } .co button.on, .co button:hover { background: var(--sunk); } .co i { height: 13px; background: var(--bar); border-radius: 0 4px 4px 0; max-width: 100%; } .who { display: flex; flex-wrap: wrap; gap: 6px 16px; font-size: .9rem; } thead th { background: var(--sunk); padding: 9px; } th button { border: 0; background: none; padding: 0; font: inherit; text-align: right; } th .act { color: var(--accent); } .more { width: 100%; padding: 12px; border: 0; background: var(--sunk); }</style>
