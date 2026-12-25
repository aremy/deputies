<script>
  import { app, byId, load, scrutins } from '../lib/store.svelte.js'
  import { M, aide, label } from '../lib/metrics.js'
  import { tip } from '../ui/tip.svelte.js'
  import Info from '../ui/Info.svelte'
  import { pc, int, day, POS } from '../lib/fmt.js'
  import Dep from '../ui/Dep.svelte'
  let a = $derived(app.route.parts[1]), b = $derived(app.route.parts[2]), A = $state(null), B = $state(null), sc = $state(null)
  scrutins().then((s) => (sc = s))
  $effect(() => { const u = a; A = null; if (u) load(`depute/${u}`).then((r) => u === a && (A = r)) }); $effect(() => { const u = b; B = null; if (u) load(`depute/${u}`).then((r) => u === b && (B = r)) })
  let opts = app.deps.filter((x) => x.actif || x.nb > 1000).sort((x, y) => x.nom.localeCompare(y.nom, 'fr'))
  const go = (i, v) => (location.hash = `#/duel/${i ? a ?? '' : v}/${i ? v : b ?? ''}`)
  const lowWins = new Set(['abst', 'deleg', 'nonsout', 'absown', 'fix', 'contra', 'host'])
  const keys = ['part', 'sol', 'jours', 'com', 'deleg', 'loy', 'abst', 'gagne', 'mots', 'inter', 'appl', 'rires', 'amd', 'amdok', 'qe', 'fix', 'contra', 'host', 'court', 'parts', 'rev']
  let cmp = $derived.by(() => {
    if (!A || !B || !sc) return null
    let same = 0, n = 0; const dif = [], th = {}
    sc.list.forEach((s, i) => { const x = +A.votes[i], y = +B.votes[i]; if (x > 1 && x < 5 && y > 1 && y < 5) { n++; const t = (th[s.th] ??= [0, 0]); t[1]++; if (x === y) { same++; t[0]++ } else dif.push({ s, x, y }) } })
    return { n, same, dif: dif.reverse().sort((p, q) => (q.s.k === 'ensemble') - (p.s.k === 'ensemble')), th: Object.entries(th).filter((t) => t[1][1] >= 15).sort((p, q) => q[1][0] / q[1][1] - p[1][0] / p[1][1]) }
  })
  let X = $derived(byId[a]), Y = $derived(byId[b])
</script>
<div class="head"><h1>{app.roast ? 'Duel au sommet' : 'Comparer deux députés'}</h1>
  <div class="controls">{#each [0, 1] as i}<select value={i ? b ?? '' : a ?? ''} onchange={(e) => go(i, e.target.value)} aria-label={i ? 'Second député' : 'Premier député'}><option value="">Choisir…</option>{#each opts as o}<option value={o.id}>{o.nom} {o.n.replace(' ' + o.nom, '')} ({o.g})</option>{/each}</select>{/each}</div></div>
{#if X && Y}
  <div class="grid g2">
    <div class="panel"><table><thead><tr><th class="r"><Dep id={a} /></th><th></th><th><Dep id={b} /></th></tr></thead><tbody>
      {#each keys as k}{const d = $derived(X[k] == null || Y[k] == null || X[k] === Y[k] ? 0 : (X[k] > Y[k]) !== lowWins.has(k) ? 1 : 2)}<tr><td class={['r num', { w: d === 1 }]}>{M[k].f(X[k])}</td><td class="k"><span {@attach tip(aide(k))}>{label(k, app.roast)}</span> <Info {k} /></td><td class={['num', { w: d === 2 }]}>{M[k].f(Y[k])}</td></tr>{/each}</tbody></table></div>
    <div class="grid" style="align-content:start">
      {#if cmp}<div class="panel"><header><h2>{cmp.n ? pc((100 * cmp.same) / cmp.n) : 'Jamais'} {cmp.n ? 'd’accord' : 'croisés'}</h2><p>{int(cmp.n)} scrutins où les deux se sont exprimés.</p></header><table><tbody>{#each cmp.th as [t, [s, n]]}<tr><td>{t}</td><td class="r num">{pc((100 * s) / n)}</td><td class="r mut">{n} votes</td></tr>{/each}</tbody></table></div>
      <div class="panel"><header><h2>{app.roast ? 'Sujets de dispute' : 'Désaccords'}</h2><p>Votes sur des textes entiers d'abord, puis les plus récents.</p></header><ul class="list">{#each cmp.dif.slice(0, 10) as z}<li><a href="#/scrutin/{z.s.n}">{z.s.t}</a> <span class="mut">{z.s.texte}, {day(z.s.d)}</span><br />{X.nom} <span class="v v{z.x}">{POS[z.x]}</span>, {Y.nom} <span class="v v{z.y}">{POS[z.y]}</span></li>{/each}</ul></div>{/if}
    </div>
  </div>
{:else}<p class="lead">Choisissez deux noms, ou partez d'une <a href="#/liens">paire remarquable</a>.</p>{/if}
<style>.k { text-align: center; color: var(--ink2); font-size: .82rem; } td.w { color: var(--accent); }</style>
