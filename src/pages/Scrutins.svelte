<script>
  import Info from '../ui/Info.svelte'
  import Mot from '../ui/Mot.svelte'
  import { A } from '../lib/aide.js'
  import { app, G, ORDER, scrutins, setQuery } from '../lib/store.svelte.js'
  import { plain, day, int, POS } from '../lib/fmt.js'
  import { tip } from '../ui/tip.svelte.js'
  let sc = $state(null), limit = $state(60); scrutins().then((s) => (sc = s))
  let q = $derived(app.route.q)
  let list = $derived.by(() => {
    if (!sc) return []
    const w = plain(q.q ?? '').split(' ').filter(Boolean)
    let l = sc.list.filter((s) => (!q.th || s.th === q.th) && (!q.k || s.k === q.k) && (!q.r || s.ok === (q.r === '1')) && (!q.serre || (s.k !== 'censure' && Math.abs(s.p - s.c) <= 3)) && (!q.aut || s.aut === q.aut) && (!q.am || !q.b || (s.pos[G[q.am].k] !== '0' && s.pos[G[q.am].k] === s.pos[G[q.b].k])) && w.every((x) => plain(s.t + ' ' + s.texte).includes(x)))
    if (q.tri === 'marge') return l.toSorted((a, b) => Math.abs(a.p - a.c) - Math.abs(b.p - b.c))
    if (q.tri === 'vide') return l.toSorted((a, b) => a.p + a.c + a.a - (b.p + b.c + b.a))
    if (q.tri === 'plein') return l.toSorted((a, b) => b.p + b.c + b.a - (a.p + a.c + a.a))
    return l.toReversed()
  })
  const C = ['#dfe4ec', '', 'var(--pour)', 'var(--contre)', 'var(--abst)'], gs = ORDER.filter((g) => g !== 'NI')
</script>
<div class="head"><h1>{app.roast ? 'Dix mille fois le même bouton' : 'Scrutins publics'} <Info a="scrutin" /></h1><p class="lead">Chaque vote nominatif de la législature, avec la position majoritaire de chaque groupe, de la gauche vers la droite.</p></div>
<div class="controls">
  <input type="search" value={q.q ?? ''} oninput={(e) => setQuery({ q: e.target.value })} placeholder="Texte, sujet, auteur d'amendement" aria-label="Filtrer" />
  <select value={q.th ?? ''} onchange={(e) => setQuery({ th: e.target.value })} aria-label="Thème"><option value="">Tous les thèmes</option>{#each sc?.themes ?? [] as t}<option>{t}</option>{/each}</select>
  <select value={q.k ?? ''} onchange={(e) => setQuery({ k: e.target.value })} aria-label="Nature"><option value="">Toute nature</option>{#each sc?.kinds ?? [] as t}<option>{t}</option>{/each}</select>
  <select value={q.r ?? ''} onchange={(e) => setQuery({ r: e.target.value })} aria-label="Résultat"><option value="">Adoptés et rejetés</option><option value="1">Adoptés</option><option value="0">Rejetés</option></select>
  <select value={q.aut ?? ''} onchange={(e) => setQuery({ aut: e.target.value })} aria-label="Auteur"><option value="">Tout auteur</option><option value="GOUV">Gouvernement</option>{#each ORDER as g}<option value={g}>{G[g].n}</option>{/each}</select>
  <select value={q.tri ?? ''} onchange={(e) => setQuery({ tri: e.target.value })} aria-label="Tri"><option value="">Plus récents</option><option value="marge">Plus serrés</option><option value="vide">Moins de votants</option><option value="plein">Plus de votants</option></select>
  <label><input type="checkbox" checked={q.serre === '1'} onchange={(e) => setQuery({ serre: e.target.checked ? '1' : '' })} /> 3 voix d'écart ou moins</label>
  {#if q.am && q.b}<button class="btn" onclick={() => setQuery({ am: '', b: '' })}>{q.am} et {q.b} d'accord : retirer</button>{/if}
</div>
<div class="panel flat"><div class="scroll"><table><thead><tr><th class="dt">Date</th><th>Objet</th><th class="r"><Mot a="pour">Pour</Mot></th><th class="r"><Mot a="contre">Contre</Mot></th><th class="r"><Mot a="abstvote">Abst.</Mot></th><th>Résultat</th><th class="gg">{#each gs as g}<span {@attach tip(A.positions)}>{g}</span>{/each}</th></tr></thead>
  <tbody>{#each list.slice(0, limit) as s (s.n)}<tr><td class="mut dt">{day(s.d)}</td><td class="o"><a href="#/scrutin/{s.n}">{s.t}</a><div class="mut">{s.texte}<span class="dm">, {day(s.d)}</span></div></td><td class="r num">{s.p}</td><td class="r num">{s.k === 'censure' ? '' : s.c}</td><td class="r num">{s.k === 'censure' ? '' : s.a}</td><td><span class="v {s.ok ? 'v2' : 'v3'}">{s.ok ? 'Adopté' : 'Rejeté'}</span></td>
    <td class="gg">{#each gs as g}{const p = $derived(+s.pos[G[g].k])}<i style="background:{C[p]}" {@attach tip(`${G[g].n} : ${p ? POS[p] : 'pas de position majoritaire'}`)}>{['', '', 'P', 'C', 'A'][p]}</i>{/each}</td></tr>{/each}</tbody></table></div>
  {#if sc && !list.length}<p style="padding:22px">Aucun scrutin ne correspond. Élargissez les filtres.</p>{/if}
  {#if list.length > limit}<button class="more" onclick={() => (limit += 100)}>Afficher la suite ({int(list.length - limit)} restants)</button>{/if}</div>
<style>.o { min-width: 270px; } .dt { white-space: nowrap; } .dm { display: none; } @media (max-width: 640px) { .dt { display: none; } .dm { display: inline; } .o { min-width: 200px; } } .gg { white-space: nowrap; font-size: 0; } .gg i { vertical-align: middle; } .gg span { display: inline-block; width: 24px; margin-right: 2px; font-size: .62rem; text-align: center; overflow: hidden; } i { display: inline-grid; place-items: center; width: 24px; height: 20px; margin-right: 2px; border-radius: 3px; color: #fff; font: 600 .7rem var(--text); } thead th { background: var(--sunk); padding: 9px; } .more { width: 100%; padding: 12px; border: 0; background: var(--sunk); }</style>
