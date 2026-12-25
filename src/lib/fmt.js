const nf = new Intl.NumberFormat('fr-FR')
const nf1 = new Intl.NumberFormat('fr-FR', { maximumFractionDigits: 1 })
export const int = (x) => (x == null ? 'n.d.' : nf.format(Math.round(x)))
export const dec = (x) => (x == null ? 'n.d.' : nf1.format(x))
export const pc = (x) => (x == null ? 'n.d.' : nf1.format(x) + ' %')
export const eur = (x) => (x == null ? 'n.d.' : x >= 1e6 ? nf1.format(x / 1e6) + ' M€' : x >= 1e4 ? nf.format(Math.round(x / 1e3)) + ' k€' : nf.format(x) + ' €')
export const big = (x) => (x >= 1e6 ? nf1.format(x / 1e6) + ' M' : int(x))
const M = ['janv.', 'févr.', 'mars', 'avr.', 'mai', 'juin', 'juil.', 'août', 'sept.', 'oct.', 'nov.', 'déc.']
export const day = (s) => (s ? `${+s.slice(8, 10)} ${M[+s.slice(5, 7) - 1]} ${s.slice(0, 4)}` : '')
export const month = (s) => (s ? `${M[+s.slice(5, 7) - 1]} ${s.slice(0, 4)}` : '')
export const plain = (s) => s.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/[-'’]/g, ' ')
export const POS = ['', 'absent', 'pour', 'contre', 'abstention', 'non-votant']
export const heures = (m) => (m < 60 ? `${m} min` : `${Math.floor(m / 60)} h ${String(m % 60).padStart(2, '0')}`)

const AN = 'https://www.assemblee-nationale.fr/dyn'
export const url = {
  scrutin: (n) => `${AN}/17/scrutins/${n}`,
  dossier: (c) => `${AN}/17/dossiers/${c}`,
  am: (u) => `${AN}/17/amendements/${u}`,
  cr: (u) => `${AN}/17/comptes-rendus/seance/${u}`,
  dep: (u) => `${AN}/deputes/${u}`,
  q: (t, n) => `${AN}/17/questions/QANR5L17${t.toUpperCase()}${n}`,
  photo: (u) => `${AN}/static/tribun/17/photos/carre/${u.slice(2)}.jpg`,
}
