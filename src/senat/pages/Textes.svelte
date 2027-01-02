<script>
  import { app, setQuery } from '../../lib/store.svelte.js'
  import { plain, day, int } from '../../lib/fmt.js'
  import { lire } from '../senat.svelte.js'
  import { A } from '../indic.js'
  import Mot from '../../ui/Mot.svelte'
  let l = $state.raw([]), limite = $state(60); lire('textes').then((x) => (l = x))
  let q = $derived(app.route.q)
  const ETATS = { loi: ['Devenus loi', (t) => t.fini], cours: ['En cours', (t) => !t.fini && /en cours/.test(t.etat)], rejete: ['Rejetés', (t) => /rejet/.test(t.etat)] }
  const cols = [['amd', 'Amendements', { t: 'Amendements', l: ['Amendements examinés au Sénat sur ce texte, en commission et en séance, y compris ceux du Gouvernement et des commissions.'], w: 'Repère les textes les plus travaillés, ou les plus disputés.' }], ['ok', 'Adoptés', { t: 'Amendements adoptés', l: ['Nombre d’amendements adoptés par le Sénat à ce stade.'], w: 'Mesure à quel point le Sénat a réécrit le texte.' }], ['int', 'Prises de parole', { t: 'Prises de parole', l: ['Interventions de sénateurs en séance publique sur ce texte.'], w: 'Montre où le débat a été le plus nourri.' }], ['scr', 'Scrutins', { t: 'Scrutins publics', l: ['Votes nominatifs tenus sur ce texte.'], w: 'Ouvre le détail de qui a voté quoi.' }]]
  let r = $derived.by(() => {
    const w = plain(q.q ?? '').split(' ').filter(Boolean)
    const f = l.filter((t) => (!q.etat || ETATS[q.etat]?.[1](t)) && (!q.or || t.orig === q.or) && (!q.fam || t.fam === q.fam) && (!q.th || t.th === q.th) && w.every((y) => plain(t.t).includes(y)))
    return q.tri ? f.toSorted((a, b) => b[q.tri] - a[q.tri]) : f
  })
</script>
<div class="head"><h1>Textes examinés au Sénat</h1><p class="lead">D'où vient chaque texte, ce que le Sénat en a fait et ce qu'il est devenu.</p></div>
<div class="controls">
  <input type="search" placeholder="Mot du titre" value={q.q ?? ''} oninput={(e) => setQuery({ q: e.target.value })} aria-label="Filtrer" />
  <select value={q.etat ?? ''} onchange={(e) => setQuery({ etat: e.target.value })} aria-label="État"><option value="">Tous les états</option>{#each Object.entries(ETATS) as [k, [n]]}<option value={k}>{n}</option>{/each}</select>
  <select value={q.or ?? ''} onchange={(e) => setQuery({ or: e.target.value })} aria-label="Origine"><option value="">Toutes origines</option><option value="S">D'abord au Sénat</option><option value="A">D'abord à l'Assemblée</option></select>
  <select value={q.fam ?? ''} onchange={(e) => setQuery({ fam: e.target.value })} aria-label="Nature"><option value="">Projets et propositions</option><option value="pjl">Projets du Gouvernement</option><option value="ppl">Propositions de loi</option><option value="ppr">Propositions de résolution</option></select>
  <select value={q.th ?? ''} onchange={(e) => setQuery({ th: e.target.value })} aria-label="Sujet"><option value="">Tous les sujets</option>{#each [...new Set(l.map((t) => t.th))].sort() as t}<option>{t}</option>{/each}</select>
  <label>Trier par <select value={q.tri ?? ''} onchange={(e) => setQuery({ tri: e.target.value })}><option value="">date</option>{#each cols as [k, n]}<option value={k}>{n.toLowerCase()}</option>{/each}</select></label><span class="nb">{int(r.length)} textes</span></div>
<div class="panel flat"><div class="scroll"><table><thead><tr><th>Texte</th><th><Mot c={A.origine}>Origine</Mot></th><th><Mot c={A.vote}>Vote du Sénat</Mot></th><th>État</th>{#each cols as [k, n, c]}<th class="r"><Mot {c}>{n}</Mot></th>{/each}</tr></thead>
  <tbody>{#each r.slice(0, limite) as t (t.id)}<tr><td class="t"><a href="#/senat/texte/{t.id}">{t.t}</a><div class="mut">{t.ty}, {t.th.toLowerCase()}, {day(t.d)}</div></td><td>{t.orig === 'S' ? 'Sénat' : t.orig === 'A' ? 'Assemblée' : ''}</td><td class="x">{t.vote ? t.vote[1].replace(/ (par le|du) Sénat/, '') : ''}</td><td class="x">{t.etat.replace(' (ppr)', '')}</td>{#each cols as [k]}<td class="r">{t[k] ? int(t[k]) : ''}</td>{/each}</tr>{/each}</tbody></table></div>
  {#if r.length > limite}<button class="more" onclick={() => (limite += 200)}>Afficher la suite ({int(r.length - limite)} restants)</button>{/if}</div>
<style>.nb { color: var(--page-ink2); font-size: .87rem; } .t { min-width: 280px; } .t a { font-weight: 550; text-decoration: none; } .t a:hover { text-decoration: underline; } .x { min-width: 120px; } thead th { background: var(--sunk); padding: 9px; } .more { width: 100%; padding: 12px; border: 0; background: var(--sunk); }</style>
