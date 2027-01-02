<script>
  import { int, day, plain } from '../../lib/fmt.js'
  import { lire } from '../senat.svelte.js'
  import { A } from '../indic.js'
  import Info from '../../ui/Info.svelte'
  import Sen from '../Sen.svelte'
  import Pile from '../Pile.svelte'
  let d = $state.raw(null), q = $state(''), tout = $state(false); lire('influence').then((x) => (d = x))
  let o = $derived(d ? d.orga.filter((x) => plain(x[0]).includes(plain(q))) : []), sel = $state(0), cur = $derived(o[Math.min(sel, o.length - 1)])
</script>
<div class="head"><h1>Influence au Sénat</h1><p class="lead">Certains sénateurs disent avec qui ils ont préparé un amendement. D'autres déposent le même texte mot pour mot dans des groupes différents. Les deux traces sont publiques.</p></div>
{#if d}
<div class="grid side">
  <div class="panel"><header><h2>Organisations citées comme source <Info c={A.organisations} /></h2><p>{int(d.n)} amendements citent leur source dans l'exposé des motifs. Les autres peuvent avoir la même origine sans le dire.</p></header>
    <Pile rows={d.orga.slice(0, tout ? 60 : 20).map(([k, n, g]) => ({ k, n, g }))} lab="230px" />{#if !tout}<button class="btn" style="margin-top:12px" onclick={() => (tout = true)}>Voir les {d.orga.length} premières</button>{/if}</div>
  <div class="panel"><header><h3>Exemples</h3></header><div class="controls"><input type="search" placeholder="Chercher une organisation" bind:value={q} oninput={() => (sel = 0)} aria-label="Organisation" /><select bind:value={sel} aria-label="Choisir">{#each o as x, i}<option value={i}>{x[0]} ({x[1]})</option>{/each}</select></div>
    {#if cur}<ul class="list">{#each cur[3] as [s, n, j, t]}<li><Sen id={s} /><div class="mut">Amendement {n}{t ? `, ${t}` : ''}, {day(j)}</div></li>{/each}</ul>{:else}<p class="mut">Aucune organisation ne correspond parmi les 60 plus citées.</p>{/if}</div>
</div>
<section class="sect"><h2>Textes quasi identiques entre groupes <Info c={A.copies} /></h2><p>{int(d.ncopies)} séries d'amendements presque mot pour mot, signées par des sénateurs de groupes différents. Les plus partagées :</p>
  <div class="panel"><ul class="list">{#each d.copies as c}<li><b>{c.l || 'Texte non précisé'}</b> <span class="mut">{c.s.length} premiers signataires, amendements {c.num.slice(0, 6).join(', ')}{c.num.length > 6 ? '…' : ''}</span><div class="ss">{#each c.s as [s]}<Sen id={s} />{/each}</div></li>{/each}</ul></div></section>
{/if}
<style>.ss { display: flex; flex-wrap: wrap; gap: 3px 16px; font-size: .87rem; margin-top: 5px; } .controls select { max-width: 100%; }</style>
