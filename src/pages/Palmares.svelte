<script>
  import { app, G, ORDER, setQuery } from '../lib/store.svelte.js'
  import { M, aide, label } from '../lib/metrics.js'
  import { tip } from '../ui/tip.svelte.js'
  import Info from '../ui/Info.svelte'
  import Dep from '../ui/Dep.svelte'
  import Bars from '../ui/Bars.svelte'
  // sens : -1 = du plus au moins ; phrase roast par catégorie
  const cats = [
    ['Présence', "L'école buissonnière", [['part', 1], ['part', -1, 'haut'], ['sol', 1], ['jours', 1], ['com', 1], ['deleg', -1], ['absown', -1], ['nonsout', -1]]],
    ['Votes', 'Les girouettes et les robots', [['abst', -1], ['ndiss', -1], ['loy', 1], ['gagne', -1], ['gagne', 1, 'bas'], ['fix', -1], ['contra', -1]]],
    ['Parole', 'Le bruit et la fureur', [['mots', -1], ['mots', 1, 'bas'], ['inter', -1], ['subies', -1], ['appl', -1], ['rires', -1], ['rappels', -1], ['long', -1], ['host', -1], ['court', -1], ['alarm', -1]]],
    ['Production', 'Les stakhanovistes', [['amd', -1], ['amdok', -1], ['amdtx', 1], ['cosign', -1], ['qe', -1], ['ppl', -1]]],
    ['Intérêts et parcours', 'Les nantis et les meubles', [['parts', -1], ['rev', -1], ['legs', -1], ['age', -1], ['age', 1, 'bas']]],
  ]
  // Titres du mode roast quand le classement est pris par le bas.
  const ENVERS = { loy: 'Électrons libres', amdtx: 'Rendement négatif' }
  const PUN = {
    part: ['Le siège est tiède, mais pas grâce à eux.', ''], 'part/haut': ['Quelqu’un devrait vérifier qu’ils ont une vie.', 'Participation la plus élevée'], sol: ['Même le jour de la photo de classe.', ''], jours: ['Avis de recherche.', ''], com: ['La commission a commencé sans eux. Et fini aussi.', ''],
    deleg: ['« Vote pour moi, j’ai piscine. »', ''], absown: ['Déposer un amendement, puis ne pas venir voter dessus.', ''], nonsout: ['Appelé trois fois au micro, l’amendement attend toujours ses parents.', ''], abst: ['Être payé pour avoir un avis, et s’abstenir d’en avoir un.', ''],
    ndiss: ['Le groupe a dit blanc.', ''], loy: ['Le chef de groupe a leur photo sur sa cible de fléchettes.', 'Loyauté la plus faible'], gagne: ['Toujours du côté du manche.', ''], 'gagne/bas': ['Abonnés à la défaite, avec constance.', 'Votes gagnants : les plus faibles'], fix: ['Pour, contre : deux boutons, c’était beaucoup.', ''], contra: ['Relire avant de signer. Ou relire avant de voter.', ''],
    mots: ['Le micro demande une prime de pénibilité.', ''], 'mots/bas': ['Le silence est d’or. Eux, c’est la Banque de France.', 'Mots prononcés : les plus discrets'], inter: ['Pas besoin de micro quand on a du coffre.', ''], subies: ['Impossible de finir une phr…', ''], appl: ['Surtout par leurs propres copains.', ''], rires: ['Volontairement ou non, le compte rendu ne précise pas.', ''], rappels: ['Le règlement, page 58, alinéa on s’ennuie.', ''], long: ['Et je conclurai en trois points.', ''],
    host: ['Les repas de famille doivent être sympas.', ''], court: ['Merci, monsieur le président, merci infiniment, merci.', ''], alarm: ['Tout va s’effondrer, sauf l’indemnité.', ''], amd: ['Imprimeurs, remerciez-les.', ''], amdok: ['Il paraît que ça sert à quelque chose, un amendement.', ''], amdtx: ['Beaucoup de râteaux, un certain courage.', "Taux d'adoption le plus faible"], cosign: ['Signent tout. Essayez avec votre note de restaurant.', ''],
    qe: ['Les ministères ont créé un filtre anti-spam.', ''], ppl: ['Une loi par insomnie.', ''], parts: ['La vie est dure, mais les coussins sont moelleux.', ''], rev: ['Député, un métier d’appoint.', ''], legs: ['Livrés avec le bâtiment.', ''], age: ['Ont connu le Minitel en commission.', ''], 'age/bas': ['Demandent encore le code du wifi au proviseur.', 'Les plus jeunes'],
  }
  let k = $derived(app.route.parts[1] ?? null), sens = $derived(app.route.parts[2] ?? '')
  let entry = $derived(k && (cats.flatMap((c) => c[2]).find((e) => e[0] === k && (e[2] ?? '') === sens) ?? [k, -1]))
  let g = $derived(app.route.q.g ?? ''), role = $derived(app.route.q.role === '1')
  let pool = $derived(app.deps.filter((x) => x.actif && x.nb >= 1000 && (!g || x.g === g) && (role || !x.role)))
  const rank = (key, dir, n) => pool.filter((x) => x[key] != null && (!/host|court|alarm/.test(key) || x.mots > 10000)).sort((a, b) => dir * (a[key] - b[key])).slice(0, n)
  const title = (key, s) => (app.roast ? (!s && ENVERS[key]) || label(key, true) + (s === 'bas' ? ', mais à l’envers' : s === 'haut' ? ', mention très bien' : '') : PUN[s ? `${key}/${s}` : key]?.[1] || M[key]?.s)
  const pun = (key, s) => PUN[s ? `${key}/${s}` : key]?.[0]
  let byG = $derived(k ? ORDER.map((q) => { const v = app.deps.filter((x) => x.actif && x.g === q && x[k] != null && x.nb >= 1000).map((x) => x[k]).sort((a, b) => a - b); return { g: q, v: v[v.length >> 1], c: G[q].c } }).filter((x) => x.v != null) : [])
</script>
<div class="head">
  <h1>{k ? title(k, sens) : app.roast ? 'Tableau de déshonneur' : 'Palmarès'}</h1>
  <p class="lead">{k ? (app.roast ? pun(k, sens) : M[k].d) : app.roast ? 'Trente-sept façons de se faire remarquer. Tout est vrai, tout est sourcé, rien n’est juste.' : 'Tous les classements individuels, de la présence aux intérêts déclarés.'}</p>
</div>
<div class="controls">
  {#if k}<a class="btn" href="#/palmares">Tous les classements</a>{/if}
  <label>Groupe <select value={g} onchange={(e) => setQuery({ g: e.target.value })}><option value="">Tous</option>{#each ORDER as q}<option value={q}>{G[q].n}</option>{/each}</select></label>
  <label><input type="checkbox" checked={role} onchange={(e) => setQuery({ role: e.target.checked ? '1' : '' })} /> Inclure les présidents (Assemblée, groupe, commission) et ex-ministres</label>
</div>
{#if k}
  <div class="grid side">
    <div class="panel"><div class="scroll"><table class="cl"><thead><tr><th class="r">Rang</th><th>Député</th><th class="ci">Circonscription</th><th class="r">{M[k].s}</th></tr></thead><tbody>
      {#each rank(k, entry[1], 50) as x, i}<tr><td class="r mut">{i + 1}</td><td><Dep id={x.id} photo /></td><td class="mut ci">{x.dep}{x.role ? `, ${x.role.toLowerCase()}` : ''}</td><td class="r num">{M[k].f(x[k])}</td></tr>{/each}
    </tbody></table></div></div>
    <div class="panel" style="align-self:start"><header><h2>Par groupe</h2><p>Valeur médiane des députés du groupe.</p></header><Bars rows={byG} f={M[k].f} lab="62px" /><h3 style="margin-top:18px">Pourquoi c'est utile</h3><p class="note">{M[k].w}</p>{#if app.roast}<p class="note" style="margin-top:8px">{M[k].d}</p>{/if}</div>
  </div>
{:else}
  {#each cats as [s, r, list]}
    <section class="sect" style="margin-top:28px"><h2 style="margin-bottom:12px">{app.roast ? r : s} <Info a={s} /></h2>
      <div class="cards">{#each list as [key, dir, sfx]}
        <article class="panel"><h3><a href="#/palmares/{key}{sfx ? '/' + sfx : ''}" {@attach tip(aide(key))}>{title(key, sfx ?? '')}</a> <Info k={key} /></h3>
          {#if app.roast}<p class="mut">{pun(key, sfx ?? '')}</p>{/if}
          <ol>{#each rank(key, dir, 5) as x, i}<li class={{ first: i === 0 }}><Dep id={x.id} photo={i === 0} /><span class="num">{M[key].f(x[key])}</span></li>{/each}</ol></article>
      {/each}</div></section>
  {/each}
  <p class="lead" style="font-size:.9rem;margin-top:20px">Députés en exercice ayant siégé pour au moins 1 000 scrutins. Les congés maladie et maternité ne figurent pas dans les données ouvertes : un chiffre bas peut avoir une excellente raison.</p>
{/if}
<style>
  .cards { display: grid; grid-template-columns: repeat(auto-fill, minmax(300px, 1fr)); gap: 14px; } .cards .panel { padding: 16px 18px; display: grid; gap: 7px; align-content: start; } h3 a { text-decoration: none; } h3 a:hover { text-decoration: underline; }
  ol { list-style: none; margin: 0; padding: 0; } li { display: flex; justify-content: space-between; align-items: center; gap: 8px; font-size: .88rem; padding: 3px 0; } li.first { font-size: 1rem; padding-bottom: 6px; }
 @media (max-width: 640px) { .ci { display: none; } }</style>
