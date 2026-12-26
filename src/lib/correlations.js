// Corrélations de rang, brutes puis « à groupe égal », avec un verdict en français.
import { M } from './metrics.js'
import { int } from './fmt.js'

// Variables sans aucun rapport avec le travail parlementaire : elles servent de témoins.
export const ABSURDES = {
  lettre: { s: 'Rang alphabétique du nom', f: (v) => String.fromCharCode(64 + v), v: (x) => { const c = x.nom.normalize('NFD').toUpperCase().charCodeAt(0) - 64; return c > 0 && c < 27 ? c : null }, d: 'Première lettre du nom de famille, de A à Z.' },
  lnom: { s: 'Longueur du nom', f: (v) => int(v) + ' signes', v: (x) => x.n.length, d: 'Nombre de caractères du prénom et du nom.' },
  dept: { s: 'Numéro de département', f: int, v: (x) => (/^\d+$/.test(x.ndep) ? +x.ndep : null), d: 'Le numéro officiel, hors Corse et circonscriptions sans numéro.' },
  circo: { s: 'Numéro de circonscription', f: int, v: (x) => (/^\d+$/.test(x.circo) ? +x.circo : null), d: 'Son numéro dans le département.' },
}
export const PLACE = { place: { s: 'Numéro de siège', f: int, v: (x) => (/^\d+$/.test(x.place) ? +x.place : null), d: "Numéro du siège dans l'hémicycle. Les groupes sont assis par blocs." } }
export const VARS = { ...ABSURDES, ...PLACE, ...Object.fromEntries(Object.entries(M).map(([k, m]) => [k, { ...m, v: (x) => (/^(host|court|alarm)$/.test(k) && x.mots <= 10000 ? null : x[k]) }])) }

// Paires qui mesurent presque la même chose ou dont l'une contient l'autre.
const LIES = [['mots', 'min', 'appl', 'subies', 'rires', 'long', 'rappels', 'inter'], ['part', 'sol', 'jours', 'ndiss', 'absownp', 'absown'], ['amd', 'amdok', 'amdtx', 'nonsout', 'nonsoutp', 'absown'], ['loy', 'ndiss'], ['age', 'anc', 'legs'], ['lnom', 'lettre']]
const lies = (a, b) => LIES.some((l) => l.includes(a) && l.includes(b))

function rangs(a) {
  const o = a.map((_, i) => i).sort((i, j) => a[i] - a[j]), r = new Array(a.length)
  for (let i = 0; i < o.length;) { let j = i; while (j < o.length && a[o[j]] === a[o[i]]) j++; for (let k = i; k < j; k++) r[o[k]] = (i + j - 1) / 2; i = j }
  return r
}
const centrer = (r, cle) => { const s = {}; r.forEach((v, i) => { const z = (s[cle[i]] ??= [0, 0]); z[0] += v; z[1]++ }); return r.map((v, i) => v - s[cle[i]][0] / s[cle[i]][1]) }
const produit = (a, b) => { let x = 0, y = 0, z = 0; a.forEach((v, i) => { x += v * b[i]; y += v * v; z += b[i] * b[i] }); return y && z ? x / Math.sqrt(y * z) : 0 }
// Probabilité (bilatérale) d'un écart au moins aussi grand par hasard, par la transformation de Fisher.
function hasard(r, n) {
  const z = Math.abs(Math.atanh(Math.min(.9999, Math.max(-.9999, r)))) * Math.sqrt(Math.max(1, n - 3)) / Math.SQRT2, t = 1 / (1 + .3275911 * z)
  return t * (.254829592 + t * (-.284496736 + t * (1.421413741 + t * (-1.453152027 + t * 1.061405429)))) * Math.exp(-z * z)
}

export const VERDICTS = {
  hasard: ['Rien à voir', 'Le lien est nul ou trop faible pour être distingué du hasard.'],
  groupe: ['Effet de groupe', "Le lien disparaît presque quand on compare des députés d'un même groupe. C'est l'étiquette politique qui parle, pas la variable."],
  inverse: ["Trompe-l'œil", "Le lien s'inverse quand on compare des députés d'un même groupe : la version brute dit le contraire de ce qui se passe dans chaque groupe."],
  cache: ['Caché', "Invisible au premier regard, le lien apparaît quand on compare des députés d'un même groupe."],
  meme: ['Évident', "Les deux chiffres mesurent en partie la même chose : le lien est réel, mais il n'apprend presque rien."],
  tient: ['Tient la route', "Le lien résiste quand on compare des députés d'un même groupe. Cela n'en fait pas une cause."],
}
export const force = (r) => { const a = Math.abs(r); return a < .1 ? 'nul' : a < .3 ? 'faible' : a < .5 ? 'net' : 'fort' }

export function analyser(deps, a, b) {
  const A = VARS[a], B = VARS[b]
  const pts = deps.filter((x) => x.actif && x.nb >= 1000 && x.g !== 'NI').map((x) => ({ x, a: A.v(x), b: B.v(x) })).filter((p) => p.a != null && p.b != null)
  const n = pts.length, cle = pts.map((p) => p.x.g), ra = rangs(pts.map((p) => p.a)), rb = rangs(pts.map((p) => p.b)), un = pts.map(() => 0)
  const r = produit(centrer(ra, un), centrer(rb, un)), rg = produit(centrer(ra, cle), centrer(rb, cle))
  const p = hasard(r, n), pg = hasard(rg, n - new Set(cle).size), brut = Math.abs(r) >= .1 && p < .01, dedans = Math.abs(rg) >= .1 && pg < .01
  const v = !brut ? (dedans && Math.abs(rg) >= .15 ? 'cache' : 'hasard') : dedans && r * rg < 0 ? 'inverse' : !dedans || Math.abs(rg) < .4 * Math.abs(r) ? 'groupe' : lies(a, b) ? 'meme' : 'tient'
  return { pts, n, r, rg, p, pg, v }
}
