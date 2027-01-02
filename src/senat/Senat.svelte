<script>
  // Aiguillage de la partie Sénat : #/senat/<rubrique>/…
  import { app } from '../lib/store.svelte.js'
  import { day, int } from '../lib/fmt.js'
  import { S, demarrer } from './senat.svelte.js'
  const pages = {
    accueil: () => import('./pages/Accueil.svelte'), palmares: () => import('./pages/Palmares.svelte'), cartes: () => import('./pages/Cartes.svelte'),
    senateurs: () => import('./pages/Senateurs.svelte'), senateur: () => import('./pages/Senateur.svelte'), groupes: () => import('./pages/Groupes.svelte'),
    scrutins: () => import('./pages/Scrutins.svelte'), scrutin: () => import('./pages/Scrutin.svelte'), textes: () => import('./pages/Textes.svelte'),
    texte: () => import('./pages/Texte.svelte'), debats: () => import('./pages/Debats.svelte'), questions: () => import('./pages/Questions.svelte'),
    liens: () => import('./pages/Liens.svelte'), influence: () => import('./pages/Influence.svelte'), comprendre: () => import('./pages/Comprendre.svelte'),
  }
  let pret = demarrer(), page = $derived(app.route.parts[1] ?? 'accueil')
</script>
{#await pret}<p class="wait">Chargement des données du Sénat…</p>
{:then}
  {#if pages[page]}{#key page}{#await pages[page]()}<p class="wait">Chargement…</p>{:then m}<m.default />{:catch}<p class="wait">Cette page n'a pas pu être chargée. Vérifiez la connexion puis rechargez.</p>{/await}{/key}
  {:else}<div class="head"><h1>Cette page n'existe pas</h1><p class="lead"><a href="#/senat">Revenir à l'accueil du Sénat</a></p></div>{/if}
  <p class="src">Sénat, du {day(S.meta.debut)} au dernier scrutin intégré, le {day(S.meta.dernier)}. {int(S.meta.conformes[0])} scrutins sur {int(S.meta.conformes[1])} recomptés à l'identique des totaux officiels. <a href="#/senat/comprendre">Sources, méthode et limites</a></p>
{:catch}<div class="head"><h1>Les données du Sénat ne se chargent pas</h1><p class="lead">Vérifiez la connexion puis rechargez. <a href="#/">Aller à l'Assemblée</a></p></div>{/await}
<style>.wait { padding: 60px 0; color: var(--page-ink2); } .src { margin-top: 48px; font-size: .85rem; color: var(--page-ink2); }</style>
