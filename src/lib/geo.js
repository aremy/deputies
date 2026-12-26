// Géographie : fond de carte, zones, moyennes par zone et classes de couleur.
import { app, G } from './store.svelte.js'
import { VARS } from './correlations.js'
import { int } from './fmt.js'
import { K, classer } from './classements.js'

// Distance à Paris : connue une fois le fond de carte chargé. Hors énumération, pour ne pas s'ajouter aux menus des autres pages.
Object.defineProperty(VARS, 'dist', { value: { s: 'Distance à Paris', f: (v) => int(v) + ' km', v: (x) => x.dist ?? null, d: 'À vol d’oiseau, entre Notre-Dame et le centre de la circonscription.' } })

let fond
/** Contours (chemins SVG) et distances, chargés une fois. */
export const carte = () => (fond ??= fetch('./geo/carte.json').then((r) => { if (!r.ok) throw new Error('Fond de carte introuvable'); return r.json() }).then((c) => {
  for (const x of app.deps) x.dist = c.dist[zone(x, 'circo')] ?? null
  return c
}).catch((e) => { fond = null; throw e }))

export const NIVEAUX = { circo: ['c', 'Circonscriptions', 'circonscription'], dep: ['d', 'Départements', 'département'], reg: ['r', 'Régions', 'région'] }
export const zone = (x, n) => (n === 'circo' ? `${x.ndep}-${+x.circo}` : n === 'dep' ? x.ndep : x.region)
// Territoires absents du fichier de contours, affichés en cases.
export const SANS = ['975', '977', '986', '987', '988'], ETRANGER = '099'
export const PETITE = ['75', '92', '93', '94']
export const outremer = (x) => /^9[78]\d/.test(x.ndep)
export const metropole = (x) => x.ndep !== ETRANGER && !outremer(x)
export const nomCirco = (x) => `${x.dep}, ${x.circo}${x.circo === '1' ? 're' : 'e'} circonscription`
export const nomZone = (x, n) => (n === 'circo' ? nomCirco(x) : n === 'dep' ? x.dep : x.region)

/** Départements ou territoires d'une bande de distance, du plus près au plus loin. */
export const BANDES = [
  ['Paris et petite couronne', (x) => PETITE.includes(x.ndep)],
  ['Moins de 200 km', (x) => metropole(x) && x.dist < 200], ['200 à 400 km', (x) => metropole(x) && x.dist < 400],
  ['400 à 600 km', (x) => metropole(x) && x.dist < 600], ['Plus de 600 km', metropole],
  ['Outre-mer', outremer], ['Étranger', (x) => x.ndep === ETRANGER],
]
export const moyenne = (l) => (l.length ? l.reduce((t, v) => t + v, 0) / l.length : null)
const mediane = (l) => { const s = l.toSorted((a, b) => a - b), n = s.length; return n ? (s[(n - 1) >> 1] + s[n >> 1]) / 2 : null }

/** Valeur de chaque député classable ; avec ecart, la différence avec la médiane de son groupe. */
export function valeurs(pool, k, ecart = false) {
  const l = classer(pool, k), med = {}
  if (!ecart) return new Map(l.map((r) => [r.id, r.v]))
  for (const g in G) med[g] = mediane(l.filter((r) => r.x.g === g).map((r) => r.v))
  return new Map(l.filter((r) => r.x.g !== 'NI').map((r) => [r.id, r.v - med[r.x.g]]))
}
/** Toutes les zones d'un niveau : { id, nom, deps, n (députés comptés), v (moyenne) }, triées, avec leur rang. */
export function zones(niveau, val) {
  const m = {}
  for (const x of app.deps) if (x.actif) { const id = zone(x, niveau); (m[id] ??= { id, nom: nomZone(x, niveau), deps: [] }).deps.push(x) }
  const l = Object.values(m).map((z) => { const v = z.deps.map((x) => val.get(x.id)).filter((y) => y != null); return { ...z, n: v.length, v: moyenne(v) } })
  l.sort((a, b) => (b.v ?? -Infinity) - (a.v ?? -Infinity))
  l.forEach((z, i) => (z.rg = z.v == null ? null : i && l[i - 1].v === z.v ? l[i - 1].rg : i + 1))
  return l
}

const BLEUS = ['#d3def0', '#a9c0e2', '#7a9bcf', '#4a70b2', '#1f427f'], DIV = ['#b4532a', '#e2a686', '#dcdfe5', '#93b1dc', '#2f5fa5']
/** Cinq classes de même effectif ; moins si beaucoup de zones sont à égalité. Pour un écart : classes symétriques autour de zéro. */
export function classes(l, ecart = false) {
  const s = l.filter((v) => v != null).toSorted((a, b) => a - b)
  if (!s.length) return { bornes: [], couleurs: [], de: () => null }
  let coupes, couleurs
  if (ecart) {
    const a = s.map(Math.abs).sort((x, y) => x - y), q = (p) => a[Math.floor(p * (a.length - 1))]
    coupes = [-q(.75), -q(.3), q(.3), q(.75)]; couleurs = DIV
  } else {
    coupes = [...new Set([.2, .4, .6, .8].map((p) => s[Math.round(p * (s.length - 1))]))].filter((v) => v > s[0])
    couleurs = { 0: [2], 1: [0, 3], 2: [0, 2, 4], 3: [0, 1, 3, 4], 4: [0, 1, 2, 3, 4] }[coupes.length].map((i) => BLEUS[i])
  }
  const de = (v) => (v == null ? null : coupes.filter((c) => v >= c).length)
  const bornes = couleurs.map((c, i) => { const d = s.filter((v) => de(v) === i); return { c, n: d.length, a: d[0], b: d.at(-1) } })
  return { bornes, couleurs, de }
}
/** Groupe le plus représenté d'une zone ; null si égalité. */
export const dominant = (deps) => {
  const n = {}; for (const x of deps) n[x.g] = (n[x.g] ?? 0) + 1
  const l = Object.entries(n).sort((a, b) => b[1] - a[1])
  return l[1]?.[1] === l[0][1] ? null : l[0][0]
}
export const cartable = (k) => !!K[k] && !K[k].groupe
