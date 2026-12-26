<script>
  // Bandeau de consentement : mêmes boutons pour accepter et refuser, rien n'est déposé tant qu'on n'a pas répondu.
  import { ID, consent, choisir } from '../lib/audience.svelte.js'
  let voir = $derived(ID && (consent.ouvert || !consent.choix))
</script>
{#if voir}
<section class="ck" aria-label="Choix sur la mesure d'audience">
  <div><h2>Acceptez-vous la mesure d'audience ?</h2>
    <p>Avec votre accord, Google Analytics dépose des cookies pour compter les visites et savoir quelles rubriques servent. Pas de publicité, et nous ne transmettons ni les députés que vous consultez ni vos recherches. Le site marche pareil si vous refusez, et vous pouvez changer d'avis en bas de chaque page. <a href="#/confidentialite">En savoir plus</a>{#if consent.choix}<br />Choix actuel : {consent.choix === 'oui' ? 'accepté' : 'refusé'}.{/if}</p></div>
  <div class="bt"><button onclick={() => choisir('non')}>Refuser</button><button onclick={() => choisir('oui')}>Accepter</button></div>
</section>
{/if}
<style>
  .ck { position: fixed; z-index: 40; left: 50%; bottom: 14px; translate: -50% 0; width: min(940px, calc(100vw - 20px)); background: var(--ink); color: #fff; border-radius: 12px; padding: 18px 22px; display: flex; gap: 24px; align-items: center; box-shadow: 0 8px 30px rgb(24 35 63 / .3); max-height: 80vh; overflow-y: auto; } h2 { font-size: 1.1rem; margin-bottom: 5px; } p { font-size: .88rem; max-width: 80ch; }
  .bt { display: flex; gap: 10px; flex: none; } button { min-width: 108px; padding: 10px 16px; border: 1px solid #fff; border-radius: 7px; background: #fff; color: var(--ink); font-weight: 600; } button:hover { background: #dfe6f2; } .ck :focus-visible { outline-color: #fff; }
  @media (max-width: 720px) { .ck { flex-direction: column; align-items: stretch; gap: 14px; padding: 16px; } .bt button { flex: 1; } }
</style>
