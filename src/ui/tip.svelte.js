// Une seule infobulle pour toute l'application : {@attach tip(texte)} ou tip({ t: titre, l: lignes }).
export const T = $state({ on: false, x: 0, y: 0, c: null, n: null })
export const tip = (c) => (node) => {
  const show = (e) => { if (!c) return; const r = node.getBoundingClientRect(); T.n = node; T.c = typeof c === 'function' ? c() : c; T.x = e.clientX ?? r.x + r.width / 2; T.y = e.clientY ?? r.y; T.on = true }
  // Au doigt, lever le doigt ne ferme pas : l'infobulle reste jusqu'au prochain toucher ailleurs (voir Tip.svelte).
  const hide = (e) => { if (e?.pointerType !== 'touch') T.on = false }
  const ev = { pointerenter: show, pointermove: show, pointerleave: hide, focus: show, blur: hide }
  for (const [k, f] of Object.entries(ev)) node.addEventListener(k, f)
  return () => { hide(); for (const [k, f] of Object.entries(ev)) node.removeEventListener(k, f) }
}
