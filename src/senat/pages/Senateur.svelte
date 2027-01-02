<script>
  import { app, G, load } from '../../lib/store.svelte.js'
  import { int, pc, day, month } from '../../lib/fmt.js'
  import { S, sid, lire, scrutins, url, POS, CLS } from '../senat.svelte.js'
  import { I, PART, FAMS, aide, vivier, classer, mediane, SORTS, A } from '../indic.js'
  import Gr from '../../ui/Gr.svelte'
  import Info from '../../ui/Info.svelte'
  import Bars from '../../ui/Bars.svelte'
  import Line from '../../ui/Line.svelte'
  import Interets from '../../ui/Interets.svelte'
  import Sen from '../Sen.svelte'
  let id = $derived(app.route.parts[2]), x = $derived(sid[id]), d = $state.raw(null), h = $state.raw(null), sc = $state.raw(null), mois = $state.raw([]), tout = $state(false)
  scrutins().then((s) => (sc = s)); lire('debats').then((b) => (mois = b.mois))
  $effect(() => { const i = id; d = null; h = null; tout = false; if (sid[i]) { lire(`s/${i}`).then((r) => i === id && (d = r)); load(`senateur/${i}`).then((r) => i === id && (h = r)).catch(() => i === id && (h = false)) } })
  const e = $derived(x?.f ? 'e' : ''), pool = vivier(), KS = Object.keys(I).filter((k) => I[k].fam !== 'Profil')
  const cl = Object.fromEntries(KS.map((k) => [k, classer(pool, k)])), med = Object.fromEntries(KS.map((k) => [k, mediane(pool.map((y) => y[k]))]))
  const rang = (k) => cl[k].find((r) => r.id === id)?.rg
  const NAT = { QE: 'Question écrite', QG: 'Question d’actualité', QOSD: 'Question orale' }, RAP = { loi: 'Texte de loi', avis: 'Avis', budget: 'Budget', info: 'Information', enquete: 'Enquête' }
</script>
{#if !x}<div class="head"><h1>Sénateur introuvable</h1><p class="lead"><a href="#/senat/senateurs">Voir tous les sénateurs</a></p></div>
{:else}
<div class="tete"><img src={url.photo(x)} alt="" onerror={(ev) => (ev.currentTarget.style.display = 'none')} />
  <div class="head"><p><a href="#/senat/senateurs">Tous les sénateurs</a></p><h1>{x.n}</h1>
    <p class="lead">{x.f ? 'Sénatrice' : 'Sénateur'}, {x.dep}. <Gr g={x.g} link={x.g !== 'NI'} /> {G[x.g].n}{x.att ? ` (${x.att}${e})` : ''}{x.cm ? `. Commission : ${S.meta.commissions[x.cm].toLowerCase()}` : ''}{x.role ? `. ${x.role[0].toUpperCase() + x.role.slice(1)}` : ''}.</p>
    <p class="mut">{x.age ? `${x.age} ans. ` : ''}{x.prof ? `${x.prof}. ` : ''}{x.actif ? `Au Sénat depuis ${Math.round(x.anc) < 1 ? 'moins d’un an' : `${Math.round(x.anc)} an${Math.round(x.anc) > 1 ? 's' : ''}`} au total, mandat en cours jusqu’en ${x.mandat}.` : `Ne siège plus depuis le ${day(x.fin)}.`} <a href={url.sen(x)} target="_blank" rel="noopener">Fiche officielle</a></p></div></div>
{#if x.mois < S.meta.moismin}<p class="panel av">{x.f ? 'Elle' : 'Il'} a siégé {x.mois < 1 ? 'moins d’un mois' : `${Math.round(x.mois)} mois`} depuis octobre 2023 : trop peu pour être classé{e}. Les chiffres sont donnés à titre indicatif.</p>{/if}
{#each FAMS.slice(0, 4) as f}
  <section class="bloc"><h2>{f}</h2><div class="tuiles">
    {#each KS.filter((k) => I[k].fam === f) as k}<a class="panel" href="#/senat/palmares/{k}"><span class="l">{I[k].s} <Info c={aide(k)} /></span><b class="num">{I[k].f(x[k])}</b><span class="mut">{rang(k) ? `${rang(k)}${rang(k) === 1 ? 'er' : 'e'} sur ${cl[k].length}, ` : ''}médiane {I[k].f(med[k])}</span></a>{/each}
    {#if f === 'Votes'}<div class="panel"><span class="l">{PART.s} <Info c={aide('part')} /></span><b class="num">{pc(x.part)}</b><span class="mut">ne prouve pas la présence : le groupe vote d'un bloc</span></div>{/if}
  </div></section>
{/each}
{#if d}
<div class="grid g2" style="margin-top:28px">
  <div class="panel"><header><h3>Votes différents de son groupe ({int(x.ndiss)}) <Info c={A.rebelles} /></h3></header>
    {#if sc}<ul class="list sc">{#each tout ? d.diss : d.diss.slice(0, 12) as [s, p, g]}{@const t = sc.list[sc.by[s]]}<li class="row"><div><a href="#/senat/scrutin/{s}">{t.t}</a><div class="mut">{day(t.d)}{t.nom ? `, ${t.nom}` : ''}</div></div><span class="v {CLS[p]}">{POS[p]}<br /><small class="mut">groupe : {POS[g]}</small></span></li>{:else}<li class="mut">Aucun.</li>{/each}</ul>{#if d.diss.length > 12 && !tout}<button class="btn" onclick={() => (tout = true)}>Voir les {d.diss.length} derniers</button>{/if}{/if}</div>
  <div class="grid" style="align-content:start">
    <div class="panel"><header><h3>Prises de parole par mois</h3></header>{#if mois.length}<Line x={mois} fx={month} f={int} series={[{ n: 'Interventions', c: 'var(--bar)', v: d.intm }]} h={170} />{/if}</div>
    <div class="panel"><header><h3>Ses {int(x.amd)} amendements <Info c={A.sorts} /></h3></header><Bars rows={SORTS.map((k, i) => ({ k, v: d.sorts[i] })).filter((r) => r.v)} f={int} lab="130px" /></div>
    {#if d.avec.length}<div class="panel"><header><h3>Signe le plus avec</h3><p>Amendements où l'un a signé celui de l'autre.</p></header><ul class="list">{#each d.avec.slice(0, 6) as [m, n]}<li class="row"><Sen id={m} /><span class="num">{int(n)}</span></li>{/each}</ul></div>{/if}</div>
</div>
<div class="grid g2" style="margin-top:16px">
  {#if d.adoptes.length}<div class="panel"><header><h3>Derniers amendements adoptés en séance</h3></header><ul class="list sc">{#each d.adoptes as [j, n, l, t]}<li><b>{l || 'Texte'}</b> <span class="mut">n° {n}, {day(j)}</span><div>{t}{t.length >= 220 ? '…' : ''}</div></li>{/each}</ul></div>{/if}
  {#if d.raps.length}<div class="panel"><header><h3>Rapports</h3></header><ul class="list sc">{#each d.raps as [j, k, t]}<li>{t || 'Sans titre publié'}<div class="mut">{RAP[k]}, {day(j)}</div></li>{/each}</ul></div>{/if}
  {#if d.props.length}<div class="panel"><header><h3>Propositions déposées en premier auteur</h3></header><ul class="list sc">{#each d.props as [j, t, ty, l]}<li>{#if l}<a href="#/senat/texte/{l}">{t}</a>{:else}{t}{/if}<div class="mut">{ty}, {day(j)}{l ? '' : ', pas encore examinée en séance'}</div></li>{/each}</ul></div>{/if}
  {#if d.quest.length}<div class="panel"><header><h3>Questions au Gouvernement</h3><p>Les {d.quest.length} dernières, sur {int(x.qe)} écrites, {int(x.qo)} orales et {int(x.qag)} d'actualité.</p></header><ul class="list sc">{#each d.quest as [j, n, r, t, rep]}<li><a href={url.question(r, j)} target="_blank" rel="noopener">{t}</a><div class="mut">{NAT[n] ?? n}, {day(j)}{n === 'QE' ? (rep ? `, réponse le ${day(rep)}` : ', sans réponse publiée') : ''}</div></li>{/each}</ul></div>{/if}
  {#if d.loc.length}<div class="panel"><header><h3>Mandats et fonctions locales en cours <Info c={aide('nloc')} /></h3></header><ul class="list">{#each d.loc as t}<li>{t}</li>{/each}</ul></div>{/if}
</div>
{/if}
{#if h}<section class="sect"><h2>Intérêts déclarés</h2><p>Déclaration à la Haute Autorité pour la transparence de la vie publique.</p><Interets h={h.hatvp} lien="https://www.hatvp.fr/le-repertoire/" /></section>{:else if h === false && x.actif}<p class="mut" style="margin-top:24px">Pas de déclaration d'intérêts exploitable pour {x.f ? 'cette sénatrice' : 'ce sénateur'} dans les données ouvertes de la HATVP. <a href="#/interets?ch=S">Voir celles des autres</a></p>{/if}
{/if}
<style>
  .tete { display: flex; gap: 22px; align-items: center; } .tete img { width: 116px; height: 116px; border-radius: 10px; object-fit: cover; margin-top: 20px; } .tete .head { flex: 1; min-width: 0; padding-bottom: 18px; } .av { margin-bottom: 16px; }
  .bloc { margin-top: 18px; } .bloc h2 { font-size: 1.15rem; margin-bottom: 8px; } .tuiles { display: grid; grid-template-columns: repeat(auto-fill, minmax(190px, 1fr)); gap: 10px; } .tuiles > * { padding: 12px 14px; display: grid; gap: 2px; align-content: start; text-decoration: none; } .tuiles a:hover { box-shadow: inset 0 0 0 1px var(--ink2); } .l { font-size: .85rem; color: var(--ink2); } .tuiles b { font-size: 1.45rem; } .tuiles .mut { font-size: .8rem; }
  .sc { max-height: 430px; overflow: auto; } .list li { font-size: .88rem; } .row .v { text-align: right; } .btn { margin-top: 10px; }
  @media (max-width: 560px) { .tete img { width: 76px; height: 76px; align-self: start; margin-top: 44px; } .tete { gap: 14px; } .tuiles { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
</style>
