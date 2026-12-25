<script>
  import Info from './Info.svelte'
  // Déclaration d'intérêts, commune aux députés et aux sénateurs.
  import { eur, day, int } from '../lib/fmt.js'
  import { app } from '../lib/store.svelte.js'
  import Bars from './Bars.svelte'
  let { h, lien = null } = $props()
  const rubs = [['pro', 'Activités professionnelles des 5 dernières années'], ['conseil', 'Activités de conseil'], ['dirigeant', 'Fonctions de direction'], ['mandats', 'Mandats électifs'], ['benevole', 'Fonctions bénévoles']]
  const last = (a) => { const y = Object.keys(a ?? {}).sort().at(-1); return y ? `${eur(a[y])} en ${y}` : '' }
  let rev = $derived(Object.entries(h.rev).filter(([, v]) => v > 0))
</script>
<div class="grid g2">
  <div class="panel">
    <header><h3>{app.roast ? 'Le bas de laine' : 'Participations financières'} <Info a="participations" /></h3><p>{h.parts.length ? `${h.parts.length} ligne${h.parts.length > 1 ? 's' : ''}, ${eur(h.total_parts)} au total` : 'Aucune participation déclarée'}</p></header>
    {#if h.parts.length}<div class="sc"><table><tbody>{#each h.parts as p}<tr><td>{p.n}{#if p.cap && p.cap !== '0'}<span class="mut">, {p.cap} % du capital</span>{/if}</td><td class="r num">{eur(p.eval)}</td></tr>{/each}</tbody></table></div>{/if}
  </div>
  <div class="panel">
    <header><h3>{app.roast ? 'Les à-côtés' : 'Revenus déclarés hors mandat parlementaire'} <Info a="revenus" /></h3><p>Activités, directions, conseil et mandats locaux. Brut ou net selon la déclaration.</p></header>
    {#if rev.length}<Bars rows={rev.map(([y, v]) => ({ k: y, v }))} f={eur} lab="44px" />{:else}<p class="mut">Aucun montant déclaré.</p>{/if}
  </div>
</div>
<div class="panel" style="margin-top:16px">
  <div class="cols">{#each rubs as [k, t]}{#if h[k].length}<section><h3>{t}</h3><ul class="list">{#each h[k] as x}<li>{x.n ?? 'Non précisé'}{#if x.chez}<span class="mut">, {x.chez}</span>{/if}<div class="mut">{[x.du && `${x.du}${x.au ? ' à ' + x.au : ', en cours'}`, last(x.ans)].filter(Boolean).join('. ')}</div></li>{/each}</ul></section>{/if}{/each}</div>
  <p class="note" style="margin-top:12px">Déclaration {h.decl === 'DIA' ? 'modifiée ' : ''}déposée le {day(h.depot)}{h.ncollab ? `, ${h.ncollab} collaborateur${h.ncollab > 1 ? 's' : ''} déclaré${h.ncollab > 1 ? 's' : ''}` : ''}. Montants tels que saisis par la personne, sans correction. {#if lien}<a href={lien} target="_blank" rel="noopener">Voir la fiche HATVP</a>{/if}</p>
</div>
<style>.sc { max-height: 320px; overflow: auto; } .cols { columns: 340px; column-gap: 34px; } section { break-inside: avoid-column; margin-bottom: 18px; } .list li { font-size: .9rem; }</style>
