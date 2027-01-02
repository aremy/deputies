<script>
  import { app, G, setQuery } from '../../lib/store.svelte.js'
  import { plain, day, int } from '../../lib/fmt.js'
  import { scrutins, VRAIS, CLS, POS } from '../senat.svelte.js'
  import { A } from '../indic.js'
  import Mot from '../../ui/Mot.svelte'
  let sc = $state.raw(null), limite = $state(60); scrutins().then((s) => (sc = s))
  let q = $derived(app.route.q)
  const GENRES = { ensemble: 'Ensemble d’un texte', amendement: 'Amendement', article: 'Article', motion: 'Motion', autre: 'Autre' }
  let l = $derived.by(() => {
    if (!sc) return []
    const w = plain(q.q ?? '').split(' ').filter(Boolean)
    return sc.list.filter((s) => (!q.k || s.k === q.k) && (!q.loi || s.loi === q.loi) && (q.serre !== '1' || Math.abs(s.p - s.c) <= 10) && (!q.ok || (q.ok === '1') === s.ok) && w.every((y) => plain(`${s.t} ${s.nom}`).includes(y))).toReversed()
  })
  let triee = $derived(q.tri === 'diss' ? l.toSorted((a, b) => b.ndiss - a.ndiss) : q.tri === 'ecart' ? l.toSorted((a, b) => Math.abs(a.p - a.c) - Math.abs(b.p - b.c)) : l)
  const L = ['', 'P', 'C', 'A']
</script>
<div class="head"><h1>Scrutins du Sénat</h1><p class="lead">Tous les votes nominatifs depuis octobre 2023, avec la position de chaque groupe.</p></div>
<div class="controls">
  <input type="search" placeholder="Mot du titre ou du texte de loi" value={q.q ?? ''} oninput={(e) => setQuery({ q: e.target.value })} aria-label="Filtrer" />
  <select value={q.k ?? ''} onchange={(e) => setQuery({ k: e.target.value })} aria-label="Objet du vote"><option value="">Tous les objets</option>{#each Object.entries(GENRES) as [k, n]}<option value={k}>{n}</option>{/each}</select>
  <select value={q.ok ?? ''} onchange={(e) => setQuery({ ok: e.target.value })} aria-label="Résultat"><option value="">Adoptés et rejetés</option><option value="1">Adoptés</option><option value="0">Rejetés</option></select>
  <label>Trier par <select value={q.tri ?? ''} onchange={(e) => setQuery({ tri: e.target.value })}><option value="">date</option><option value="diss">désaccords internes</option><option value="ecart">écart de voix</option></select></label>
  <label><input type="checkbox" checked={q.serre === '1'} onchange={(e) => setQuery({ serre: e.target.checked ? '1' : '' })} /> Dix voix d'écart ou moins</label>
  {#if q.loi && sc}<button class="btn" onclick={() => setQuery({ loi: '' })}>{sc.list.find((s) => s.loi === q.loi)?.nom} ×</button>{/if}<span class="nb">{int(l.length)} scrutins</span></div>
<div class="panel flat"><div class="scroll"><table><thead><tr><th>Scrutin</th><th class="r">Pour</th><th class="r">Contre</th><th>Résultat</th>{#each VRAIS as g}<th class="p"><Mot c={{ ...A.pos, t: G[g].n }}>{g}</Mot></th>{/each}<th class="r"><Mot c={A.rebelles}>Désaccords</Mot></th></tr></thead>
  <tbody>{#each triee.slice(0, limite) as s (s.id)}<tr><td class="t"><a href="#/senat/scrutin/{s.id}">{s.t}</a><div class="mut">{day(s.d)}{s.nom ? `, ${s.nom}` : ''}</div></td><td class="r">{s.p}</td><td class="r">{s.c}</td><td class="v {s.ok ? 'v2' : 'v3'}">{s.ok ? 'Adopté' : 'Rejeté'}</td>{#each VRAIS as g}<td class="p v {CLS[s.g[g]]}" title={POS[s.g[g]] ? `${g} : ${POS[s.g[g]]}` : ''}>{L[s.g[g]]}</td>{/each}<td class="r">{s.ndiss}</td></tr>{/each}</tbody></table></div>
  {#if triee.length > limite}<button class="more" onclick={() => (limite += 150)}>Afficher la suite ({int(triee.length - limite)} restants)</button>{/if}</div>
<style>.nb { color: var(--page-ink2); font-size: .87rem; } .t { min-width: 320px; } .t a { text-decoration: none; font-weight: 550; display: -webkit-box; -webkit-line-clamp: 3; line-clamp: 3; -webkit-box-orient: vertical; overflow: hidden; } .t a:hover { text-decoration: underline; } .p { text-align: center; padding-inline: 5px; } thead th { background: var(--sunk); padding-block: 9px; font-size: .76rem; } .more { width: 100%; padding: 12px; border: 0; background: var(--sunk); } .controls .btn { max-width: 100%; text-align: left; }</style>
