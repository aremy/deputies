// État de la partie Sénat. Ses groupes rejoignent G (sigles et couleurs) sans entrer dans ORDER, réservé à l'Assemblée.
import { load, G } from '../lib/store.svelte.js'
import { ETRANGER } from '../lib/geo.js'

export const S = $state({ meta: null, sen: [] })
export const sid = {}    // matricule → sénateur
export const ORDRE = []  // sigles, de la gauche vers la droite
export const VRAIS = []  // les mêmes, sans les non-inscrits
export const lire = (nom) => load(nom, 'senat')

let pret
export const demarrer = () => (pret ??= Promise.all([lire('meta'), lire('senateurs')]).then(([meta, d]) => {
  meta.groupes.forEach(([g, n, c], k) => { G[g] ??= { g, n, c, k: 100 + k }; ORDRE.push(g); if (g !== 'NI') VRAIS.push(g) })
  const sen = lignes(d)
  for (const x of sen) sid[x.id] = x
  S.meta = meta; S.sen = sen
}).catch((e) => { pret = null; throw e }))

export const lignes = (d) => d.rows.map((r) => Object.fromEntries(d.cols.map((c, i) => [c, r[i]])))

let scr
export const scrutins = () => (scr ??= lire('scrutins').then((d) => {
  const list = lignes(d)
  for (const s of list) { s.nom = d.lois[s.loi] ?? ''; s.g = Object.fromEntries(VRAIS.map((g, i) => [g, +s.pos[i]])) }
  return { list, by: Object.fromEntries(list.map((s, i) => [s.id, i])) }
}).catch((e) => { scr = null; throw e }))

/** Votes nominatifs : { matricule → 1 pour, 2 contre, 3 abstention, 4 non-votant }. Absent de la liste : ne siégeait pas. */
export async function votesDe(id) {
  const [ses, n] = id.split('-')
  const [ids, b] = await Promise.all([lire('votes/ids'), lire(`votes/${ses}-${Math.floor(n / 50)}`)])
  return Object.fromEntries(ids.map((m, i) => [m, +b[id][i]]).filter(([, v]) => v))
}
export const POS = ['', 'pour', 'contre', 'abstention', 'non-votant']
export const CLS = ['', 'v2', 'v3', 'v4', 'v1']
export const COUL = { 1: 'var(--pour)', 2: 'var(--contre)', 3: 'var(--abst)' }

// Carte : les sénateurs de l'étranger et de Saint-Martin partagent une case avec leurs voisins.
const ZONES = { 997: ETRANGER, 998: ETRANGER, 99: ETRANGER, 978: '977' }
export const zone = (x) => ZONES[x.ndep] ?? x.ndep
export const nomZone = (x) => ({ [ETRANGER]: 'Français établis hors de France', 977: 'Saint-Barthélemy et Saint-Martin' })[zone(x)] ?? x.dep

const slug = (x) => x.replace(/œ/g, 'oe').normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().replace(/[^a-z0-9]+/g, '_')
const SITE = 'https://www.senat.fr'
export const url = {
  sen: (x) => `${SITE}/senateur/${slug(x.nom)}_${slug(x.prenom)}${x.id.toLowerCase()}.html`,
  photo: (x) => `${SITE}/senimg/${slug(x.nom)}_${slug(x.prenom)}${x.id.toLowerCase()}_carre.jpg`,
  scrutin: (id) => { const [a, n] = id.split('-'); return `${SITE}/scrutin-public/${a}/scr${a}-${n}.html` },
  dossier: (s) => `${SITE}/dossier-legislatif/${s}.html`,
  question: (ref, d) => `${SITE}/questions/base/${d.slice(0, 4)}/q${ref}.html`,
}
