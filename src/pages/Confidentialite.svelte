<script>
  import { ID, consent } from '../lib/audience.svelte.js'
</script>
<div class="head"><h1>Confidentialité et cookies</h1><p class="lead">Ce que ce site enregistre sur vous, avec quel accord, et comment changer d'avis.</p></div>
<div class="panel art">
  <h2>En bref</h2>
  {#if ID}
  <p>Aucun cookie n'est déposé sans votre accord. Si vous acceptez, Google Analytics compte les visites. Pas de publicité, pas de compte, pas de revente de données.</p>
  <p><b>Votre choix : {consent.choix === 'oui' ? 'accepté' : consent.choix === 'non' ? 'refusé' : 'pas encore exprimé, donc aucune mesure'}.</b></p>
  <p><button class="btn" onclick={() => (consent.ouvert = true)}>Modifier mon choix</button></p>
  <h2>Mesure d'audience</h2>
  <dl>
    <dt>But</dt><dd>Savoir combien de personnes viennent, d'où, et quelles rubriques servent, pour améliorer le site.</dd>
    <dt>Base légale</dt><dd>Votre consentement (article 82 de la loi Informatique et Libertés, article 6.1.a du RGPD). Refuser n'a aucune conséquence.</dd>
    <dt>Ce qui est envoyé</dt><dd>La rubrique vue (« palmarès, participation », « une fiche de député »), la durée, le type d'appareil et de navigateur, la langue, une localisation approximative, le site de provenance, l'usage de la recherche, les réglages d'affichage, l'arrivée en bas de page et le nom du site officiel ouvert.</dd>
    <dt>Ce qui ne l'est pas</dt><dd>Le nom du député, du groupe ou du scrutin consulté, et les mots cherchés. Ils pourraient laisser deviner des opinions politiques.</dd>
    <dt>Cookies</dt><dd><code>_ga</code> et <code>_ga_{ID.slice(2)}</code> : ils distinguent les visiteurs. Durée de 13 mois au plus, sans prolongation à chaque visite.</dd>
    <dt>Votre réponse</dt><dd>Enregistrée dans votre navigateur seulement, elle vous est redemandée après 6 mois.</dd>
    <dt>Destinataires</dt><dd>L'éditeur du site et Google Ireland Limited, son sous-traitant. Des données peuvent être traitées aux États-Unis par Google LLC, qui adhère au cadre de protection des données UE–États-Unis. <a href="https://policies.google.com/privacy?hl=fr" target="_blank" rel="noopener">Règles de confidentialité de Google</a>.</dd>
  </dl>
  {:else}
  <p>Ce site ne mesure pas son audience et ne dépose aucun cookie.</p>
  {/if}
  <h2>Sans votre accord, qui voit quoi ?</h2>
  <p>Comme pour tout site, votre adresse IP est transmise aux serveurs qui l'affichent : GitHub, qui héberge les pages, l'Assemblée nationale et le Sénat, qui fournissent les photos des députés et des sénateurs.</p>
  <h2>Vos droits</h2>
  <p>Vous pouvez demander l'accès à vos données, leur effacement, ou vous opposer à leur usage, et retirer votre accord à tout moment. L'éditeur du site se joint par <a href="https://github.com/aremy/deputies/issues" target="_blank" rel="noopener">la page du projet sur GitHub</a>. Cette page est publique : n'y écrivez rien de personnel. Vous pouvez aussi saisir la <a href="https://www.cnil.fr/fr/plaintes" target="_blank" rel="noopener">CNIL</a>.</p>
  <h2>Données sur les parlementaires</h2>
  <p>Elles viennent de sources publiques officielles et concernent l'exercice du mandat. <a href="#/methode">Sources, calculs et limites</a>.</p>
</div>
<style>.art { display: grid; gap: 12px; padding: 30px; } .art h2 { margin-top: 16px; } .art h2:first-child { margin: 0; } dl { margin: 0; display: grid; grid-template-columns: 170px minmax(0, 72ch); gap: 9px 18px; } dt { font-weight: 650; } dd { margin: 0; } @media (max-width: 640px) { .art { padding: 18px 14px; } dl { grid-template-columns: minmax(0, 1fr); gap: 2px; } dd { margin-bottom: 9px; } }</style>
