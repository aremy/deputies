<script>
  import { app, boot } from './lib/store.svelte.js'
  import { day } from './lib/fmt.js'
  import Search from './ui/Search.svelte'
  import Tip from './ui/Tip.svelte'
  import Cookies from './ui/Cookies.svelte'
  import { ID, consent, page as mesurer, reglages, lecture, evenement, lienSortant } from './lib/audience.svelte.js'
  import Home from './pages/Home.svelte'

  // Chaque page est chargée à la demande.
  const pages = {
    deputes: () => import('./pages/Deputes.svelte'), depute: () => import('./pages/Depute.svelte'), duel: () => import('./pages/Duel.svelte'),
    groupes: () => import('./pages/Groupes.svelte'), scrutins: () => import('./pages/Scrutins.svelte'), scrutin: () => import('./pages/Scrutin.svelte'),
    liens: () => import('./pages/Liens.svelte'), debats: () => import('./pages/Debats.svelte'), influence: () => import('./pages/Influence.svelte'),
    interets: () => import('./pages/Interets.svelte'), senat: () => import('./senat/Senat.svelte'), projections: () => import('./pages/Projections.svelte'),
    palmares: () => import('./pages/Palmares.svelte'), bizarreries: () => import('./pages/Bizarreries.svelte'), comprendre: () => import('./pages/Comprendre.svelte'), textes: () => import('./pages/Textes.svelte'), methode: () => import('./pages/Methode.svelte'),
    cartes: () => import('./pages/Cartes.svelte'), confidentialite: () => import('./pages/Confidentialite.svelte'), budget: () => import('./pages/Budget.svelte'),
  }
  const nav = [
    ['palmares', 'Palmarès'], ['cartes', 'Cartes'], ['deputes', 'Députés'], ['groupes', 'Groupes'], ['scrutins', 'Scrutins'], ['textes', 'Textes'],
    ['debats', 'Débats'], ['liens', 'Liens'], ['influence', 'Influence'], ['interets', 'Intérêts'], ['projections', 'Projections'], ['bizarreries', 'Bizarreries'], ['comprendre', 'Comprendre'],
  ]
  const navSenat = [
    ['palmares', 'Palmarès'], ['cartes', 'Cartes'], ['senateurs', 'Sénateurs'], ['groupes', 'Groupes'], ['scrutins', 'Scrutins'], ['textes', 'Textes'],
    ['debats', 'Débats'], ['questions', 'Questions'], ['liens', 'Liens'], ['influence', 'Influence'], ['comprendre', 'Comprendre'],
  ]
  // Fiche ou détail → onglet à allumer.
  const PARENT = { depute: 'deputes', duel: 'deputes', scrutin: 'scrutins', senateur: 'senateurs', texte: 'textes' }
  let ready = boot()
  let open = $state(false)
  let page = $derived(app.route.parts[0]), senat = $derived(page === 'senat'), onglet = $derived(senat ? app.route.parts[1] : page)
  $effect(() => { onglet; page; open = false })
  // Anciennes adresses.
  $effect(() => { if (page === 'senateur') location.replace(`#/senat/senateur/${app.route.parts[1] ?? ''}`) })
  $effect(() => { if (page === 'roast') location.replace('#/bizarreries') })
  $effect(mesurer)
  $effect(reglages)
  $effect(() => { if (app.search) evenement('search_opened') })
  function key(e) {
    if ((e.key === 'k' && (e.metaKey || e.ctrlKey)) || (e.key === '/' && !/INPUT|SELECT|TEXTAREA/.test(document.activeElement.tagName))) { e.preventDefault(); app.search = true }
  }
</script>

<svelte:window onkeydown={key} onclickcapture={lienSortant} onauxclickcapture={lienSortant} onscrollend={lecture} />
<a class="skip" href="#contenu" onclick={(e) => { e.preventDefault(); document.getElementById('contenu').focus() }}>Aller au contenu</a>
<header class="top">
  <div class="in">
    <a class="logo" href={senat ? '#/senat' : '#/'}>
      <svg viewBox="0 0 32 18" width="30" height="17" aria-hidden="true"><path d="M1 17a15 15 0 0 1 30 0h-5a10 10 0 0 0-20 0zM9 17a7 7 0 0 1 14 0h-4a3 3 0 0 0-6 0z" fill="currentColor" /></svg>
      <b class={{ ecrit: senat }}>Hémicycle</b>{#if senat}<span>Sénat</span>{/if}
    </a>
    <nav class={{ open }} aria-label="Rubriques">
      {#each senat ? navSenat : nav as [k, s] (s)}<a href="#/{senat ? 'senat/' : ''}{k}" aria-current={(PARENT[onglet] ?? onglet) === k ? 'page' : undefined}>{s}</a>{/each}
    </nav>
    <a class="bud" href="#/budget" aria-current={page === 'budget' ? 'page' : undefined} title="Où va l'argent public"><svg viewBox="0 0 16 14" width="15" height="13" aria-hidden="true"><path d="M0 1h5v3H0zM0 6h5v2H0zM0 10h5v3H0zM11 1h5v6h-5zM11 9h5v4h-5z" fill="currentColor" /><path d="M5 2.5c3 0 3 1.5 6 1.5M5 7c3 0 3-1.5 6-1.5M5 11.5c3 0 3-.5 6-.5" fill="none" stroke="currentColor" opacity=".55" /></svg>Budget</a>
    <a class="bud" href={senat ? '#/' : '#/senat'} title={senat ? 'Revenir aux députés' : 'Le même suivi pour les sénateurs'}>{senat ? 'Assemblée' : 'Sénat'}</a>
    <button class="find" onclick={() => (app.search = true)} aria-label="Chercher un parlementaire ou un scrutin" title="Raccourci : /"><svg viewBox="0 0 16 16" width="15" height="15" aria-hidden="true"><path d="M7 2a5 5 0 1 0 0 10A5 5 0 0 0 7 2zm4 9 4 4" fill="none" stroke="currentColor" stroke-width="1.8" /></svg><span>Chercher</span></button>
    <button class="burger" aria-expanded={open} aria-label="Menu" onclick={() => (open = !open)}>{open ? 'Fermer' : 'Menu'}</button>
  </div>
</header>

<main class="wrap" id="contenu" tabindex="-1">
  {#await ready}
    <p class="wait">Chargement des données…</p>
  {:then}
    {#if !page}
      <Home />
    {:else if pages[page]}
      {#key page}
        {#await pages[page]()}<p class="wait">Chargement…</p>{:then m}<m.default />{:catch}<p class="wait">Cette page n'a pas pu être chargée. Vérifiez la connexion puis rechargez.</p>{/await}
      {/key}
    {:else}
      <div class="head"><h1>Cette page n'existe pas</h1><p class="lead"><a href="#/">Revenir à l'accueil</a> ou <a href="#/deputes">chercher un député</a>.</p></div>
    {/if}
    <footer>
      <p>Données officielles de l'Assemblée nationale, de la HATVP et du Sénat (Licence Ouverte).{#if !senat} Dernier scrutin intégré : {day(app.meta.dernier)}. 17<sup>e</sup> législature.{/if}</p>
      <p class="pied"><a href={senat ? '#/senat/comprendre' : '#/methode'}>Méthode, limites et définitions</a><a href="#/confidentialite">Confidentialité et cookies</a>{#if ID}<button onclick={() => (consent.ouvert = true)}>Gérer les cookies</button>{/if}</p>
    </footer>
  {:catch e}
    <div class="head"><h1>Les données ne se chargent pas</h1><p class="lead">{e.message}. Lancez <code>npm run data</code> pour les générer, puis rechargez la page.</p></div>
  {/await}
</main>
{#if app.search}<Search />{/if}
<Cookies />
<Tip />

<style>
  .skip { position: absolute; left: -999px; } .skip:focus { left: 8px; top: 8px; background: #fff; color: #18233f; padding: 8px; z-index: 50; }
  .top { position: sticky; top: 0; z-index: 20; background: var(--bg); border-bottom: 1px solid var(--page-line); transition: background .35s; }
  .in { max-width: 1320px; margin: 0 auto; padding: 9px 24px; display: flex; align-items: center; gap: 12px; }
  .logo { font: 700 1.2rem var(--disp); text-decoration: none; display: flex; gap: 8px; align-items: center; color: var(--page-link); }
  nav { display: flex; gap: 1px; flex: 1; min-width: 0; }
  .logo b { font-weight: inherit; }
  .logo span { font: 600 .8rem var(--text); padding: 2px 7px; border-radius: 4px; background: var(--page-link); color: var(--bg); }
  nav a { text-decoration: none; padding: 6px 5px; font-size: .87rem; border-radius: 5px; color: var(--page-ink2); white-space: nowrap; }
  nav a:hover { color: var(--page-ink); } nav a[aria-current] { color: var(--page-ink); font-weight: 650; box-shadow: inset 0 -2px var(--page-link); border-radius: 0; }
  .bud { display: inline-flex; align-items: center; gap: 6px; text-decoration: none; white-space: nowrap; font-size: .87rem; font-weight: 600; padding: 5px 10px; border-radius: 6px; color: var(--page-link); background: color-mix(in srgb, var(--page-link) 9%, transparent); }
  .bud:hover, .bud[aria-current] { background: color-mix(in srgb, var(--page-link) 18%, transparent); }
  .find { background: none; border: 1px solid var(--page-line); border-radius: 6px; padding: 5px 9px; font-size: .85rem; color: var(--page-ink2); white-space: nowrap; }
  .find svg { display: none; }
  .burger { display: none; background: none; border: 0; padding: 6px; }
  footer { margin-top: 64px; padding-top: 18px; border-top: 1px solid var(--page-line); color: var(--page-ink2); font-size: .85rem; display: flex; justify-content: space-between; gap: 20px; flex-wrap: wrap; }
  .pied { display: flex; flex-wrap: wrap; align-items: baseline; align-content: start; gap: 6px 18px; } .pied button { border: 0; background: none; padding: 0; color: inherit; text-decoration: underline; text-decoration-color: color-mix(in srgb, currentColor 35%, transparent); text-underline-offset: 3px; }
  .wait { padding: 60px 0; color: var(--page-ink2); }
  main:focus { outline: none; }
  @media (max-width: 1350px) {
    .in { flex-wrap: wrap; padding: 9px 14px; gap: 10px; } .logo { margin-right: auto; } .burger { display: block; }
    nav { display: none; flex-basis: 100%; order: 9; flex-wrap: wrap; } nav.open { display: flex; } nav a { padding: 9px 12px; }
  }
  @media (max-width: 480px) { .in { gap: 6px; } .logo > svg, .logo .ecrit { display: none; } .logo span { font-size: .95rem; } .bud { padding: 5px 8px; } .bud svg { display: none; } .find { padding: 6px 7px; display: grid; } .find svg { display: block; } .find span { display: none; } .burger { padding: 6px 2px; } }
</style>
