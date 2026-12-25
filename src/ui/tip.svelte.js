// Une seule infobulle pour toute l'application : use:tip={texte} ou {titre, lignes}.
export const T = $state({ on: false, x: 0, y: 0, c: null })
export function tip(node, content) {
  let c = content
  const show = (e) => { if (!c) return; const r = node.getBoundingClientRect(); T.c = typeof c === 'function' ? c() : c; T.x = e.clientX ?? r.x + r.width / 2; T.y = e.clientY ?? r.y; T.on = true }
  const hide = () => (T.on = false)
  node.addEventListener('pointerenter', show); node.addEventListener('pointermove', show); node.addEventListener('pointerleave', hide)
  node.addEventListener('focus', show); node.addEventListener('blur', hide)
  return { update(n) { c = n }, destroy() { hide(); node.removeEventListener('pointerenter', show); node.removeEventListener('pointermove', show); node.removeEventListener('pointerleave', hide) } }
}
