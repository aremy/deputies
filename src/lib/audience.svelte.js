// Mesure d'audience (Google Analytics 4), conforme aux recommandations de la CNIL :
//   - rien n'est chargé ni déposé avant un accord explicite ; refuser est aussi simple qu'accepter ;
//   - le choix est redemandé après six mois et peut être retiré à tout moment ;
//   - on n'envoie jamais quel député, sénateur, groupe ou scrutin est consulté, ni ce qui est cherché :
//     ces informations pourraient révéler des opinions politiques (article 9 du RGPD).
import { app } from './store.svelte.js'
import { K } from './classements.js'

// Identifiant du flux GA4 de ce site (« G-… »). Vide : aucune mesure, et aucun bandeau.
export const ID = import.meta.env.VITE_GA_ID || 'G-VG0DMQCCRQ'
const CLE = 'hemicycle-audience', SIX_MOIS = 182 * 864e5, TREIZE_MOIS = 395 * 86400

function lire() {
  try { const c = JSON.parse(localStorage.getItem(CLE)); return c && Date.now() - c.date < SIX_MOIS ? c.choix : null } catch { return null }
}
export const consent = $state({ choix: ID ? lire() : null, ouvert: false })

function gtag() { window.dataLayer.push(arguments) }
let pret = false
function demarrer() {
  window[`ga-disable-${ID}`] = false
  if (pret) return
  pret = true
  window.dataLayer = window.dataLayer || []
  gtag('consent', 'default', { analytics_storage: 'granted', ad_storage: 'denied', ad_user_data: 'denied', ad_personalization: 'denied' })
  // Avant 'js' : le script de Google démarre à cette commande, et ignore les réglages donnés ensuite.
  gtag('set', { ...lieu(), page_referrer: provenance(), send_page_view: false, allow_google_signals: false, allow_ad_personalization_signals: false, cookie_expires: TREIZE_MOIS, cookie_update: false, cookie_path: location.pathname })
  gtag('js', new Date())
  gtag('config', ID)
  const s = document.createElement('script')
  s.async = true
  s.src = `https://www.googletagmanager.com/gtag/js?id=${ID}`
  document.head.append(s)
}
function arreter() {
  window[`ga-disable-${ID}`] = true
  for (const c of document.cookie.split('; ')) {
    const n = c.split('=')[0]
    if (/^_ga/.test(n)) for (const d of ['', `;domain=${location.hostname}`, `;domain=.${location.hostname}`]) for (const p of ['/', location.pathname]) document.cookie = `${n}=;max-age=0;path=${p}${d}`
  }
}
/** Enregistre le choix ('oui' ou 'non') et l'applique aussitôt. */
export function choisir(choix) {
  try { localStorage.setItem(CLE, JSON.stringify({ choix, date: Date.now() })) } catch { /* navigation privée : le choix vaut pour cette visite */ }
  consent.choix = choix; consent.ouvert = false
  if (choix === 'non') arreter()
}

const RUBRIQUES = new Set(['palmares', 'cartes', 'deputes', 'depute', 'duel', 'groupes', 'scrutins', 'scrutin', 'textes', 'debats', 'liens', 'influence', 'interets', 'senat', 'projections', 'bizarreries', 'comprendre', 'methode', 'confidentialite', 'budget'])
const SENAT = new Set(['palmares', 'cartes', 'senateurs', 'senateur', 'groupes', 'scrutins', 'scrutin', 'textes', 'texte', 'debats', 'questions', 'liens', 'influence', 'comprendre'])
/** Rubrique vue, sans rien qui identifie une personne : '/depute', '/palmares/part'… */
function rubrique() {
  const [r, k] = app.route.parts
  if (!r) return '/'
  if (!RUBRIQUES.has(r)) return '/introuvable'
  if (r === 'senat') return k ? `/senat/${SENAT.has(k) ? k : 'introuvable'}` : '/senat'
  return `/${r}${/^(palmares|cartes)$/.test(r) && (K[k] || k === 'groupe') ? '/' + k : ''}`
}
const lieu = () => ({ page_location: location.origin + location.pathname.replace(/\/$/, '') + rubrique(), page_title: rubrique() })
const provenance = () => { try { return document.referrer ? new URL(document.referrer).origin + '/' : '' } catch { return '' } }
const actif = () => ID && consent.choix === 'oui'

/** Page vue : à appeler dans un effet, qui se relance à chaque changement de rubrique ou d'accord. */
let derniere = ''
export function page() {
  const r = rubrique()
  if (!actif()) { derniere = ''; return }
  demarrer()
  if (r === derniere) return
  derniere = r
  gtag('set', lieu())
  // Au Sénat, le second niveau est une rubrique, pas un indicateur.
  const [, nom, indicateur] = r.startsWith('/senat/') ? ['', r.slice(1).replace('/', '_')] : r.split('/')
  gtag('event', 'page_view', { section: nom || 'accueil', ...(indicateur && { metric: indicateur }) })
}
// Réglages d'affichage suivis : seulement ces valeurs-là, jamais un groupe, un lieu ou un texte saisi.
const REGLAGES = { n: ['decoupage', { circo: 'circonscriptions', dep: 'departements', reg: 'regions' }], e: ['valeur', { 1: 'ecart_au_groupe' }], vue: ['classement', { groupes: 'groupes' }], ordre: ['ordre', { pire: 'inverse' }] }
const vus = new Set()
/** Réglage choisi, compté une fois par rubrique et par visite. */
export function reglages() {
  const r = rubrique(), q = app.route.q
  if (!actif()) return
  for (const [k, [nom, valeurs]] of Object.entries(REGLAGES)) {
    const valeur = valeurs[q[k]], cle = `${r} ${nom} ${valeur}`
    if (valeur && !vus.has(cle)) { vus.add(cle); evenement('setting_chosen', { setting: `${nom} : ${valeur}` }) }
  }
}
/** Bas de page atteint, une fois par rubrique et par visite. */
export function lecture() {
  const cle = `lu ${derniere}`
  if (!actif() || vus.has(cle) || scrollY < 400 || scrollY + innerHeight < document.documentElement.scrollHeight - 250) return
  vus.add(cle); evenement('reading_completed')
}
export const evenement = (nom, d = {}) => { if (actif()) gtag('event', nom, d) }
/** Clic vers un site officiel : on note le site, jamais la page ouverte. Appelé en premier (capture), il cache le clic
 *  au script de Google, dont les « mesures améliorées » enverraient l'adresse complète, donc le député consulté. */
export function lienSortant(e) {
  const a = e.target.closest?.('a[href^="http"]')
  if (!actif() || !a || a.hostname === location.hostname) return
  e.stopImmediatePropagation()
  evenement('external_link_opened', { external_site: a.hostname })
}
