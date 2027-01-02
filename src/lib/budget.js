// Comptes publics : chargement, unités et calculs. Les fichiers viennent de outils/budget.py. Montants en milliards d'euros.
import { dec, int } from './fmt.js'

const cache = {}
const lire = (n) => (cache[n] ??= fetch(`./budget/${n}.json`).then((r) => { if (!r.ok) throw new Error('Comptes publics introuvables'); return r.json() }).catch((e) => { delete cache[n]; throw e }))
export const comptes = () => lire('comptes').then(preparer)
export const etat = () => lire('etat')

// Une couleur par caisse, la même partout.
export const CAISSES = {
  etat: { n: 'État', c: '#2f5fb3', d: "L'État et les organismes qu'il finance (universités, CNRS…)." },
  secu: { n: 'Sécurité sociale', c: '#0f9a8a', d: 'Assurance maladie, retraites de base et complémentaires, famille, chômage, hôpitaux publics.' },
  coll: { n: 'Collectivités locales', c: '#c77d0a', d: 'Communes, intercommunalités, départements, régions et leurs organismes.' },
}
export const PAYS = { EU27_2020: 'Union européenne', FR: 'France', DE: 'Allemagne', IT: 'Italie', ES: 'Espagne', NL: 'Pays-Bas', BE: 'Belgique', SE: 'Suède', DK: 'Danemark', FI: 'Finlande', AT: 'Autriche', PL: 'Pologne', PT: 'Portugal' }

const deux = new Intl.NumberFormat('fr-FR', { minimumFractionDigits: 2, maximumFractionDigits: 2 })
const pct = (x) => (Math.abs(x) >= 10 ? dec(x) : deux.format(x))
const sou = (x) => (x !== 0 && Math.abs(x) < 0.01 ? 'moins de 1 centime' : deux.format(x) + ' €')
export const md = (x) => (x == null ? 'n.d.' : Math.abs(x) >= 1 ? (Math.abs(x) >= 100 ? int(x) : dec(x)) + ' Md€' : Math.abs(x) >= 0.001 ? (Math.abs(x) >= 0.01 ? int(x * 1e3) : dec(x * 1e3)) + ' M€' : x === 0 ? '0 €' : int(x * 1e6) + ' k€')
// v : valeur dans l'unité, d'après le montant et le rang de l'année ; f : texte ; s : libellé court ; q : ce que l'unité permet de voir.
export const UNITES = {
  md: { s: 'Milliards €', v: (x) => x, f: md, q: 'Le montant réel. Utile pour les ordres de grandeur, trompeur pour comparer des époques ou des pays.' },
  pib: { s: '% du PIB', v: (x, c, i) => (100 * x) / c.pib[i], f: (x) => pct(x) + ' %', q: 'Le poids dans la richesse produite en un an. La meilleure unité pour comparer des années ou des pays.' },
  rec: { s: 'Pour 100 € de recettes', v: (x, c, i) => (100 * x) / c.rec[i], f: sou, q: "Ce que représente chaque poste quand l'administration encaisse 100 €. Le total des dépenses dépasse 100 € : la différence est empruntée." },
  dep: { s: 'Pour 100 € dépensés', v: (x, c, i) => (100 * x) / c.dep[i], f: sou, q: 'La part de chaque poste dans la dépense publique totale.' },
  hab: { s: '€ par habitant', v: (x, c, i) => (1000 * x) / c.pop[i], f: (x) => int(x) + ' €', q: "Le montant divisé par toute la population, enfants compris. C'est une moyenne, pas ce que chacun paie ou reçoit." },
}
export const dire = (u, x, c, i) => (x == null || c.pib[i] == null ? 'n.d.' : UNITES[u].f(UNITES[u].v(x, c, i)))

/** Ajoute le rang de l'année détaillée et la matrice recettes → dépenses. */
function preparer(c) {
  if (c.flux) return c
  c.i = c.annees.indexOf(c.an)
  const K = ['etat', 'secu', 'coll'], F = Object.keys(c.depenses).filter((k) => k.length === 4)
  F.sort((a, b) => c.depenses[b].s[c.i] - c.depenses[a].s[c.i])
  // Versements nets entre caisses. Dans cet ordre, l'argent ne revient jamais en arrière.
  const net = (a, b) => c.versements[`${a}-${b}`] - c.versements[`${b}-${a}`]
  const V = [['etat', 'secu', net('etat', 'secu')], ['etat', 'coll', net('etat', 'coll')], ['secu', 'coll', net('secu', 'coll')]]
  const deficit = Object.fromEntries(K.map((k) => [k, Math.max(0, c.caisses[k].dep - c.caisses[k].rec)]))
  const R = [...c.recettes.toSorted((a, b) => b.s[c.i] - a.s[c.i]).map((r) => ({ k: r.k, n: r.n, c: r.c })), { k: 'emprunt', n: 'Emprunt', c: deficit }]
  for (const r of R) r.v = K.reduce((a, k) => a + r.c[k], 0)
  const sort = Object.fromEntries(K.map((k) => [k, F.reduce((a, f) => a + c.depenses[f].c[k], 0) + V.filter((v) => v[0] === k).reduce((a, v) => a + v[2], 0)]))
  // Une fois encaissé, l'argent se mélange : chaque recette finance les dépenses de la caisse au prorata.
  const suivre = (r) => {
    const q = { ...r.c }, par = []
    for (const [a, b, v] of V) { const x = (q[a] * v) / sort[a]; par.push([a, b, x]); q[b] += x }
    return { q, par, f: Object.fromEntries(F.map((f) => [f, K.map((k) => (q[k] * c.depenses[f].c[k]) / sort[k])])) }
  }
  const M = Object.fromEntries(R.map((r) => [r.k, suivre(r)]))
  c.flux = { K, F, R, V, M, sort }
  return c
}
/** Où va une recette : [{ f, v }], en part de 100. */
export const usages = (c, r) => { const t = c.flux.M[r].f, l = c.flux.F.map((f) => ({ f, v: t[f].reduce((a, b) => a + b, 0) })), s = l.reduce((a, x) => a + x.v, 0); return l.map((x) => ({ ...x, v: (100 * x.v) / s })).sort((a, b) => b.v - a.v) }
/** D'où vient l'argent d'une fonction : [{ r, v }], en part de 100. */
export const origines = (c, f) => { const l = c.flux.R.map((r) => ({ r, v: c.flux.M[r.k].f[f].reduce((a, b) => a + b, 0) })), s = l.reduce((a, x) => a + x.v, 0); return l.map((x) => ({ ...x, v: (100 * x.v) / s })).sort((a, b) => b.v - a.v) }
