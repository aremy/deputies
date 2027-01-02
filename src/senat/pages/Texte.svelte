<script>
  import { app, G } from '../../lib/store.svelte.js'
  import { day, int, pc } from '../../lib/fmt.js'
  import { lire, scrutins, url } from '../senat.svelte.js'
  import Bars from '../../ui/Bars.svelte'
  import Sen from '../Sen.svelte'
  let l = $state.raw(null), sc = $state.raw(null); lire('textes').then((x) => (l = x)); scrutins().then((s) => (sc = s))
  let t = $derived(l?.find((x) => x.id === app.route.parts[2])), votes = $derived(sc && t ? sc.list.filter((s) => s.loi === t.id).toReversed() : []), tout = $state(false)
  let ordre = $derived(votes.toSorted((a, b) => (b.k === 'ensemble') - (a.k === 'ensemble')))
</script>
{#if t}
<div class="head"><p><a href="#/senat/textes">Tous les textes du Sénat</a></p><h1 style="font-size:clamp(1.6rem,3.4vw,2.6rem)">{t.t}</h1>
  <p class="lead">{t.orig === 'S' ? 'Examiné d’abord au Sénat. ' : t.orig === 'A' ? 'Arrivé de l’Assemblée nationale. ' : ''}{t.vote ? `${t.vote[1][0].toUpperCase() + t.vote[1].slice(1)} le ${day(t.vote[0])}. ` : ''}État : {t.etat.replace(' (ppr)', '')}. {#if t.sig}<a href={url.dossier(t.sig)} target="_blank" rel="noopener">Dossier officiel</a>{/if}</p>{#if t.au}<p>Texte déposé par <Sen id={t.au} /></p>{/if}</div>
<div class="grid side">
  <div class="panel"><header><h2>Votes nominatifs ({votes.length})</h2></header><ul class="list">{#each tout ? ordre : ordre.slice(0, 25) as s (s.id)}<li class="row"><div><a href="#/senat/scrutin/{s.id}">{s.t}</a><div class="mut">{day(s.d)}</div></div><span class="v {s.ok ? 'v2' : 'v3'}">{s.ok ? 'Adopté' : 'Rejeté'}<br /><small class="mut">{s.p} à {s.c}</small></span></li>{:else}<li class="mut">Aucun scrutin public : le Sénat a voté à main levée.</li>{/each}</ul>{#if ordre.length > 25 && !tout}<button class="btn" onclick={() => (tout = true)}>Voir les {ordre.length} scrutins</button>{/if}</div>
  <div class="grid" style="align-content:start"><div class="panel"><header><h3>{int(t.amd)} amendements, {int(t.ok)} adoptés</h3><p>{t.amd ? `Soit ${pc((100 * t.ok) / t.amd)} de ceux examinés au Sénat. ` : ''}Premiers signataires par groupe :</p></header>{#if t.g.length}<Bars rows={t.g.map(([g, v]) => ({ g, v, c: G[g].c }))} f={int} lab="74px" />{:else}<p class="mut">Aucun amendement de sénateur.</p>{/if}</div>
    <div class="panel"><p><b class="num" style="font-size:1.5rem">{int(t.int)}</b> prises de parole de sénateurs en séance</p></div></div>
</div>
{:else if l}<div class="head"><h1>Texte introuvable</h1><p class="lead"><a href="#/senat/textes">Voir tous les textes</a></p></div>{/if}
<style>.list li { font-size: .9rem; } .row .v { text-align: right; } .btn { margin-top: 10px; }</style>
