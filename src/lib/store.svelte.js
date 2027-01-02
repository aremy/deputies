// État global : route (hash), données chargées une seule fois.
const parse = () => {
  const [path, qs = ''] = location.hash.replace(/^#\/?/, '').split('?')
  return { parts: path.split('/').filter(Boolean).map(decodeURIComponent), q: Object.fromEntries(new URLSearchParams(qs)) }
}

export const app = $state({ route: parse(), meta: null, deps: null, search: false })

addEventListener('hashchange', () => {
  const before = app.route.parts.join('/')
  app.route = parse()
  if (app.route.parts.join('/') !== before) scrollTo(0, 0)
})

/** Met à jour les filtres dans l'URL sans empiler l'historique : chaque vue est partageable. */
export function setQuery(q) {
  const clean = Object.entries({ ...app.route.q, ...q }).filter(([, v]) => v !== '' && v != null)
  const qs = new URLSearchParams(clean).toString()
  history.replaceState(null, '', '#/' + app.route.parts.map(encodeURIComponent).join('/') + (qs ? '?' + qs : ''))
  app.route = parse()
}

const cache = new Map()
/** Lit un fichier de données ; dossier : « data » (Assemblée) ou « senat ». */
export function load(name, dossier = 'data') {
  const cle = `${dossier}/${name}`
  if (!cache.has(cle)) {
    cache.set(cle, fetch(`./${cle}.json`).then((r) => {
      if (!r.ok) throw new Error(`Le fichier ${name} est introuvable`)
      return r.json()
    }).catch((e) => { cache.delete(cle); throw e }))
  }
  return cache.get(cle)
}

export const G = {}      // sigle → { n, c, k, s }
export const byId = {}   // id → député
export const ORDER = []

export async function boot() {
  const [meta, d] = await Promise.all([load('meta'), load('deputes')])
  meta.groupes.forEach(([g, n, c, s], k) => { G[g] = { g, n, c, s, k }; ORDER.push(g) })
  const deps = d.rows.map((r) => Object.fromEntries(d.cols.map((c, i) => [c, r[i]])))
  for (const x of deps) {
    byId[x.id] = x
    // Taux, plus justes que des nombres bruts pour comparer ; vides quand la base est trop petite.
    x.absownp = x.own >= 20 ? (100 * x.absown) / x.own : null
    x.nonsoutp = x.amd >= 50 ? (100 * x.nonsout) / x.amd : null
  }
  app.meta = meta
  app.deps = deps
}

let scr
export async function scrutins() {
  if (!scr) {
    scr = load('scrutins').then((s) => {
      const list = s.rows.map((r) => ({ n: r[0], d: r[1], t: r[2], k: s.kinds[r[3]], texte: s.textes[r[4]], th: s.themes[r[5]], p: r[6], c: r[7], a: r[8], ok: !!r[9], pos: r[10], ty: r[11], aut: r[12], ad: r[13], dem: r[14], am: r[15] }))
      return { list, by: Object.fromEntries(list.map((x) => [x.n, x])), themes: s.themes, kinds: s.kinds }
    })
  }
  return scr
}

/** Votes nominatifs d'un scrutin : { id → code } */
export async function votesOf(n) {
  const [ids, chunk] = await Promise.all([load('votes/groupes'), load(`votes/${Math.floor((n - 1) / 100)}`)])
  const s = chunk[n]
  return Object.fromEntries(ids.ids.map((u, i) => [u, +s[i]]))
}
