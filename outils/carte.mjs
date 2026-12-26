// Fabrique public/geo/carte.json, le fond de carte du site. À relancer seulement si le découpage change :
//   node outils/carte.mjs circos.geojson
// Source : « Contours géographiques des circonscriptions législatives », ministère de l'Intérieur, data.gouv.fr, Licence Ouverte.
//   https://www.data.gouv.fr/datasets/contours-geographiques-des-circonscriptions-legislatives
import { execFileSync } from 'node:child_process'
import { mkdtempSync, readFileSync, writeFileSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join, resolve } from 'node:path'

const tmp = mkdtempSync(join(tmpdir(), 'carte-')), src = join(tmp, 'source.json')
const ms = (...a) => execFileSync('npx', ['-y', 'mapshaper@0.8.32', ...a], { stdio: ['ignore', 'ignore', 'inherit'], maxBuffer: 1e9 })
const lire = (f) => JSON.parse(readFileSync(join(tmp, f), 'utf8')).features
// Certaines copies du fichier contiennent aussi des points : on ne garde que les contours.
const brut = JSON.parse(readFileSync(resolve(process.argv[2] ?? ''), 'utf8'))
writeFileSync(src, JSON.stringify({ type: 'FeatureCollection', features: brut.features.filter((f) => f.geometry.type !== 'Point').map((f) => ({ type: 'Feature', geometry: f.geometry, properties: { dep: f.properties.dep, id_circo: f.properties.id_circo } })) }))
// Région de chaque département, telle que l'Assemblée la nomme : lue dans les données du site.
const { cols, rows } = JSON.parse(readFileSync('public/data/deputes.json', 'utf8'))
const region = Object.fromEntries(rows.map((r) => [r[cols.indexOf('ndep')], r[cols.indexOf('region')]]))

// Morceaux de carte : départements, projection, cadre [x, y, largeur, hauteur], surface minimale gardée (m²), simplification (m).
const METRO = "!/^97/.test(dep)", PC = "['75','92','93','94'].indexOf(dep) >= 0"
const VUES = [
  ['metro', METRO, 'EPSG:2154', [0, 0, 1000, 960], 4e6, 1100],
  ['paris', PC, 'EPSG:2154', [0, 985, 330, 290], 1e4, 90],
  ['971', "dep === '971'", 'EPSG:5490', [360, 985, 150, 135], 2e6, 500],
  ['972', "dep === '972'", 'EPSG:5490', [530, 985, 130, 135], 1e6, 450],
  ['973', "dep === '973'", 'EPSG:2972', [690, 985, 150, 135], 5e7, 3000],
  ['974', "dep === '974'", 'EPSG:2975', [360, 1145, 150, 130], 1e6, 450],
  ['976', "dep === '976'", 'EPSG:4471', [530, 1145, 130, 130], 5e5, 300],
]
const vues = {}, dist = {}
for (const [id, filtre, proj, [X, Y, W, H], mini, pas] of VUES) {
  ms('-i', src, '-filter', filtre, '-proj', proj, '-clean', 'gap-fill-area=2km2', '-simplify', 'weighted', 'planar', `interval=${pas}`, 'keep-shapes', '-filter-islands', `min-area=${mini}`, '-clean',
    '-each', `reg = ${JSON.stringify(region)}[dep]`, '-o', join(tmp, 'c.json'), 'format=geojson',
    '-dissolve', 'dep', 'copy-fields=reg', '-o', join(tmp, 'd.json'), 'format=geojson', '-dissolve', 'reg', '-o', join(tmp, 'r.json'), 'format=geojson')
  const c = lire('c.json'), anneaux = (g) => (g.type === 'Polygon' ? [g.coordinates] : g.coordinates).flat()
  let [x0, y0, x1, y1] = [Infinity, Infinity, -Infinity, -Infinity]
  for (const f of c) for (const [x, y] of anneaux(f.geometry).flat()) { x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y) }
  const k = Math.min(W / (x1 - x0), H / (y1 - y0)), dx = X + (W - k * (x1 - x0)) / 2, dy = Y + (H - k * (y1 - y0)) / 2
  // Chemin SVG en dixièmes d'unité, en pas relatifs : deux fois plus court qu'en coordonnées absolues.
  const chemin = (g) => anneaux(g).map((a) => {
    const p = a.map(([x, y]) => [Math.round((dx + k * (x - x0)) * 10), Math.round((dy + k * (y1 - y)) * 10)])
    let s = '', [u, v] = p[0]
    for (const [x, y] of p.slice(1, -1)) { if (x === u && y === v) continue; s += `${x - u},${y - v} `; u = x; v = y }
    return s ? `M${p[0].join(',')}l${s.trim()}z`.replace(/,-/g, '-').replace(/ -/g, '-') : ''
  }).join('')
  const objet = (l, cle) => Object.fromEntries(l.filter((f) => f.geometry).map((f) => [cle(f.properties), chemin(f.geometry)]))
  vues[id] = { c: objet(c, (p) => `${p.dep}-${+p.id_circo.slice(-2)}`), d: objet(lire('d.json'), (p) => p.dep), r: id === 'paris' ? {} : objet(lire('r.json'), (p) => p.reg) }
}
// Distance à vol d'oiseau entre le centre de la circonscription et Notre-Dame (point zéro des routes), en km.
ms('-i', src, '-points', 'inner', '-o', join(tmp, 'p.json'), 'format=geojson')
const rad = Math.PI / 180, km = (lon, lat) => { const a = Math.sin((lat - 48.8534) * rad / 2) ** 2 + Math.cos(48.8534 * rad) * Math.cos(lat * rad) * Math.sin((lon - 2.3488) * rad / 2) ** 2; return Math.round(12742 * Math.asin(Math.sqrt(a))) }
for (const f of lire('p.json')) dist[`${f.properties.dep}-${+f.properties.id_circo.slice(-2)}`] = km(...f.geometry.coordinates)
// Absents du fichier source : distance au chef-lieu.
for (const [d, lon, lat, n] of [['975', -56.18, 46.78, 1], ['977', -62.95, 17.99, 1], ['986', -176.17, -13.28, 1], ['987', -149.57, -17.54, 3], ['988', 166.45, -22.27, 2]]) for (let i = 1; i <= n; i++) dist[`${d}-${i}`] = km(lon, lat)
writeFileSync('public/geo/carte.json', JSON.stringify({ vues, dist }))
console.log(Object.entries(vues).map(([k, v]) => `${k} ${Object.keys(v.c).length}`).join(', '), Object.keys(dist).length)
