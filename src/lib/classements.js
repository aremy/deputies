// Sens de lecture de chaque indicateur et classements, pour les députés comme pour les groupes.
//   pol : 1 = plus c'est haut, mieux c'est ; -1 = plus c'est bas, mieux c'est ; 0 = neutre
//   haut / bas : [titre du bout du classement, qui s'y trouve]
//   gr : valeur du groupe (par défaut, moyenne par député) ; gu : comment elle est obtenue
import { app, ORDER, G } from './store.svelte.js'
import { M } from './metrics.js'
import { pc, dec } from './fmt.js'

const VOTES = 'tous les votes du groupe réunis', MED = 'médiane de ses députés', AMD = 'tous ses amendements réunis', MOTS = 'tous les mots du groupe réunis'
const somme = (g, k) => app.deps.reduce((t, x) => t + (x.g === g ? x[k] ?? 0 : 0), 0)
const membres = (g) => app.deps.filter((x) => x.g === g && x.actif)
const part = (a, b) => (b ? (100 * a) / b : null)

export const K = {
  part: { fam: 'Présence', pol: 1, star: 1, haut: ['Les plus assidus', 'ceux qui ont pris part au plus grand nombre de votes'], bas: ['Les moins assidus', 'ceux qui ont le moins voté'], gr: (g) => g.part, gu: VOTES },
  sol: { fam: 'Présence', pol: 1, star: 1, haut: ['Là quand ça compte', 'ceux qui manquent le moins de votes importants'], bas: ['Absents quand ça compte', 'ceux qui manquent le plus de votes importants'], gr: (g) => g.partsol, gu: VOTES },
  com: { fam: 'Présence', pol: 1, star: 1, haut: ['Les piliers de commission', 'ceux qui assistent au plus de réunions de leur commission'], bas: ['Les fantômes de commission', 'ceux qui assistent au moins de réunions de leur commission'], gr: (g) => g.com, gu: MED },
  absownp: { fam: 'Présence', pol: -1, star: 1, haut: ['Absents pour leur propre texte', 'ceux qui manquent le plus souvent le vote sur leur propre amendement'], bas: ['Fidèles à leurs textes', 'ceux qui sont presque toujours là pour voter leur propre amendement'], gr: (g) => part(somme(g.g, 'absown'), somme(g.g, 'own')), gu: AMD },
  jours: { fam: 'Présence', pol: 1, haut: ['Les plus souvent vus', 'ceux qui laissent une trace le plus grand nombre de jours'], bas: ['Les plus rarement vus', 'ceux dont on trouve le moins souvent une trace'], gr: (g) => g.jours, gu: MED },
  dempart: { fam: 'Présence', pol: 1, groupe: 1, s: 'Présence à ses propres scrutins', f: pc, d: "Quand un groupe demande lui-même un scrutin public, part de ses membres qui y votent.", w: "Réclamer un vote nominatif puis ne pas venir voter est un paradoxe facile à vérifier.", haut: ['Demandent et viennent', 'les groupes les plus présents aux votes qu’ils réclament'], bas: ['Demandent sans venir', 'les groupes les plus absents aux votes qu’ils réclament'], gr: (g) => g.dempart, gu: 'moyenne des scrutins qu’il a demandés' },
  deleg: { fam: 'Présence', pol: 0, haut: ['Délèguent le plus', 'ceux dont le vote est le plus souvent exprimé par un collègue'], bas: ['Délèguent le moins', 'ceux qui votent presque toujours eux-mêmes'], gr: (g) => g.deleg, gu: VOTES },
  contra: { fam: 'Votes', pol: -1, star: 1, haut: ['Se contredisent le plus', 'ceux qui ont le plus souvent voté contre un amendement qu’ils avaient signé'], bas: ['Se contredisent le moins', 'ceux qui n’ont pas ou presque pas voté contre leur propre signature'] },
  fix: { fam: 'Votes', pol: -1, haut: ['Corrigent le plus', 'ceux qui ont le plus souvent déclaré s’être trompés de vote'], bas: ['Corrigent le moins', 'ceux qui n’ont pas ou presque pas rectifié de vote'] },
  loy: { fam: 'Votes', pol: 0, star: 1, haut: ['Les plus fidèles au groupe', 'ceux qui votent presque toujours comme leur groupe'], bas: ['Les plus indépendants', 'ceux qui s’écartent le plus souvent de leur groupe'], gr: (g) => g.coh, gu: 'cohésion : part des votants qui suivent la majorité du groupe' },
  ndiss: { fam: 'Votes', pol: 0, haut: ['Le plus de votes dissidents', 'ceux qui ont voté le plus de fois contre leur groupe'], bas: ['Le moins de votes dissidents', 'ceux qui ont voté le moins de fois contre leur groupe'] },
  abst: { fam: 'Votes', pol: 0, haut: ['S’abstiennent le plus', 'ceux qui choisissent le plus souvent l’abstention'], bas: ['S’abstiennent le moins', 'ceux qui tranchent presque toujours'], gr: (g) => g.abst, gu: VOTES },
  gagne: { fam: 'Votes', pol: 0, haut: ['Le plus souvent gagnants', 'ceux dont le vote correspond le plus souvent au résultat'], bas: ['Le plus souvent perdants', 'ceux dont le vote correspond le moins souvent au résultat'], gr: (g) => g.gagne, gu: 'position majoritaire du groupe, scrutin par scrutin' },
  host: { fam: 'Parole', pol: -1, star: 1, haut: ['Les plus hostiles', 'ceux qui emploient le plus de mots hostiles'], bas: ['Les moins hostiles', 'ceux qui emploient le moins de mots hostiles'], gr: (g) => g.lex.hostile, gu: MOTS },
  court: { fam: 'Parole', pol: 1, haut: ['Les plus courtois', 'ceux qui emploient le plus de mots courtois ou de compromis'], bas: ['Les moins courtois', 'ceux qui en emploient le moins'], gr: (g) => g.lex.courtois, gu: MOTS },
  mots: { fam: 'Parole', pol: 0, star: 1, haut: ['Les plus bavards', 'ceux qui ont prononcé le plus de mots'], bas: ['Les plus discrets', 'ceux qui ont prononcé le moins de mots'] },
  inter: { fam: 'Parole', pol: 0, haut: ['Interrompent le plus', 'ceux qui lancent le plus de remarques sans micro'], bas: ['Interrompent le moins', 'ceux qui n’en lancent pas ou presque pas'] },
  subies: { fam: 'Parole', pol: 0, haut: ['Les plus interrompus', 'ceux qui font le plus réagir la salle'], bas: ['Les moins interrompus', 'ceux que personne ou presque n’interrompt'] },
  appl: { fam: 'Parole', pol: 0, haut: ['Les plus applaudis', 'ceux dont les interventions sont le plus souvent applaudies'], bas: ['Les moins applaudis', 'ceux dont les interventions sont le moins souvent applaudies'] },
  rires: { fam: 'Parole', pol: 0, haut: ['Font le plus rire', 'ceux qui déclenchent le plus de rires et de sourires'], bas: ['Font le moins rire', 'ceux qui n’en déclenchent pas ou presque pas'] },
  rappels: { fam: 'Parole', pol: 0, haut: ['Invoquent le plus le règlement', 'ceux qui font le plus de rappels au règlement'], bas: ['Invoquent le moins le règlement', 'ceux qui n’en font pas ou presque pas'] },
  long: { fam: 'Parole', pol: 0, haut: ['Les plus longues tirades', 'ceux qui ont tenu le plus long discours d’un seul tenant'], bas: ['Les plus brefs', 'ceux dont la plus longue intervention est la plus courte'] },
  alarm: { fam: 'Parole', pol: 0, haut: ['Les plus alarmistes', 'ceux qui emploient le plus de mots de crise ou de danger'], bas: ['Les moins alarmistes', 'ceux qui en emploient le moins'], gr: (g) => g.lex.alarmiste, gu: MOTS },
  amdok: { fam: 'Production', pol: 1, star: 1, haut: ['Changent le plus la loi', 'ceux qui ont fait adopter le plus d’amendements'], bas: ['Changent le moins la loi', 'ceux qui ont fait adopter le moins d’amendements'] },
  amdtx: { fam: 'Production', pol: 1, haut: ['Les plus efficaces', 'ceux dont les amendements soumis au vote sont le plus souvent adoptés'], bas: ['Les moins efficaces', 'ceux dont les amendements soumis au vote sont le plus souvent rejetés'], gr: (g) => part(g.sorts[0], g.sorts[0] + g.sorts[1]), gu: AMD },
  nonsoutp: { fam: 'Production', pol: -1, haut: ['Abandonnent le plus', 'ceux dont les amendements restent le plus souvent sans défenseur'], bas: ['Abandonnent le moins', 'ceux dont les amendements sont presque toujours défendus'], gr: (g) => part(g.sorts[4], g.sorts.reduce((a, b) => a + b, 0)), gu: AMD },
  amd: { fam: 'Production', pol: 0, haut: ['Déposent le plus', 'ceux qui ont déposé le plus d’amendements'], bas: ['Déposent le moins', 'ceux qui ont déposé le moins d’amendements'] },
  cosign: { fam: 'Production', pol: 0, haut: ['Cosignent le plus', 'ceux qui ajoutent le plus souvent leur nom au texte d’un collègue'], bas: ['Cosignent le moins', 'ceux qui le font le moins'] },
  qe: { fam: 'Production', pol: 0, haut: ['Écrivent le plus aux ministres', 'ceux qui ont déposé le plus de questions écrites'], bas: ['Écrivent le moins aux ministres', 'ceux qui en ont déposé le moins'] },
  qag: { fam: 'Production', pol: 0, haut: ['Interrogent le plus le Gouvernement', 'ceux qui ont posé le plus de questions en séance'], bas: ['Interrogent le moins le Gouvernement', 'ceux qui en ont posé le moins'] },
  ppl: { fam: 'Production', pol: 0, haut: ['Proposent le plus de lois', 'ceux qui ont déposé le plus de propositions'], bas: ['Proposent le moins de lois', 'ceux qui en ont déposé le moins'] },
  parts: { fam: 'Profil', pol: 0, star: 1, haut: ['Les plus gros portefeuilles', 'ceux qui déclarent le plus de participations financières, en valeur'], bas: ['Les plus petits portefeuilles', 'ceux qui n’en déclarent pas ou peu'], gr: (g) => part(g.actionnaires, g.nhat), gf: pc, gu: 'part de ses députés déclarant au moins une participation' },
  rev: { fam: 'Profil', pol: 0, haut: ['Les plus gros revenus annexes', 'ceux qui déclarent le plus de revenus hors mandat parlementaire'], bas: ['Les plus petits revenus annexes', 'ceux qui n’en déclarent pas ou peu'], gr: (g) => mediane(membres(g.g).map((x) => x.rev)), gf: M.rev.f, gu: MED },
  anc: { fam: 'Profil', pol: 0, haut: ['Les plus anciens', 'ceux qui siègent depuis le plus longtemps, tous mandats cumulés'], bas: ['Les plus récents', 'ceux qui siègent depuis le moins longtemps'], gr: (g) => g.anc, gu: MED },
  age: { fam: 'Profil', pol: 0, haut: ['Les plus âgés', 'les doyens'], bas: ['Les plus jeunes', 'les benjamins'], gr: (g) => g.age, gu: MED },
}
export const FAMS = ['Présence', 'Votes', 'Parole', 'Production', 'Profil']
export const SENS = {
  1: { t: 'Plus haut = mieux', c: 'pos', d: 'Indicateur positif : une valeur élevée est un bon point.' },
  '-1': { t: 'Plus bas = mieux', c: 'neg', d: 'Indicateur négatif : une valeur élevée est un mauvais point.' },
  0: { t: 'Neutre', c: 'neu', d: 'Indicateur neutre : une valeur élevée ou basse n’est ni bien ni mal.' },
}
// Définition d'un indicateur, individuel ou propre aux groupes.
export const def = (k) => M[k] ?? K[k]
const mediane = (l) => { const v = l.filter((x) => x != null).sort((a, b) => a - b), n = v.length; return n ? (v[(n - 1) >> 1] + v[n >> 1]) / 2 : null }

// Les deux bouts d'un classement. debut : rang 1 (les meilleurs, ou la valeur la plus haute si l'indicateur est neutre).
export const bouts = (k) => {
  const { pol, haut, bas } = K[k], [d, f] = pol === -1 ? [bas, haut] : [haut, bas]
  return { debut: { t: d[0], d: d[1], n: pol ? 'Meilleurs' : 'Le plus', c: pol ? 'pos' : 'neu' }, fin: { t: f[0], d: f[1], n: pol ? 'Pires' : 'Le moins', c: pol ? 'neg' : 'neu' } }
}
// Infobulle d'un classement : ce qui est mesuré, puis ce que l'ordre veut dire.
export const aideRang = (k, groupes = false) => {
  const b = bouts(k), m = def(k), z = (x) => (groupes ? x.d.replace(/^ceux/, 'les groupes') : x.d)
  return {
    t: m.s, l: [m.d, ...(groupes ? [`Pour un groupe : ${K[k].gu ?? 'moyenne par député'}.`] : [])],
    o: [SENS[K[k].pol].d, `${b.debut.n} : ${z(b.debut)}.`, `${b.fin.n} : ${z(b.fin)}.`], w: m.w,
  }
}

const lexique = new Set(['host', 'court', 'alarm'])
/** Députés classables : en exercice, au moins 1 000 scrutins, hors présidences et anciens ministres sauf demande. */
export const vivier = ({ g = '', role = false } = {}) => app.deps.filter((x) => x.actif && x.nb >= 1000 && (!g || x.g === g) && (role || !x.role))

/** Classe des lignes { v } du rang 1 au dernier ; à valeur égale, même rang. */
const ranger = (l, k) => {
  const s = K[k].pol === -1 ? 1 : -1
  l.sort((a, b) => s * (a.v - b.v))
  l.forEach((r, i) => (r.rg = i && l[i - 1].v === r.v ? l[i - 1].rg : i + 1))
  return l
}
export const classer = (pool, k) => ranger(pool.filter((x) => x[k] != null && (!lexique.has(k) || x.mots > 10000)).map((x) => ({ id: x.id, x, v: x[k] })), k)
export const fmtG = (k) => K[k].gf ?? (K[k].gr ? def(k).f : (v) => (v == null ? 'n.d.' : k === 'mots' || v >= 100 ? M[k].f(v) : dec(v)))
/** Classement des groupes, à partir de groupes.json ; les non-inscrits n'en sont pas un. */
export const classerG = (gr, k) => ranger(ORDER.filter((g) => g !== 'NI').map((g) => {
  const l = membres(g).filter((x) => x[k] != null)
  return { id: g, g, c: G[g].c, v: K[k].gr ? K[k].gr(gr.groupes.find((x) => x.g === g)) : l.length ? l.reduce((t, x) => t + x[k], 0) / l.length : null }
}).filter((r) => r.v != null), k)

/** n premières lignes d'un bout. S'il y a trop d'ex æquo pour en choisir n, on le dit au lieu de citer des noms au hasard. */
export const extrait = (cl, fin, n) => {
  const l = fin ? cl.toReversed() : cl
  if (!l.length) return { rows: [], reste: 0, egal: 0 }
  const egal = l.filter((r) => r.v === l[0].v).length
  if (egal > n) return { rows: [], reste: 0, egal, v: l[0].v }
  const rows = l.slice(0, n)
  return { rows, reste: l.slice(n).filter((r) => r.v === rows.at(-1).v).length, egal: 0 }
}
