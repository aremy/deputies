<script>
  import { app, load } from '../lib/store.svelte.js'
  import Interets from '../ui/Interets.svelte'
  let id = $derived(app.route.parts[1]), d = $state(null), err = $state(false)
  $effect(() => { d = null; err = false; load(`senateur/${id}`).then((r) => (d = r)).catch(() => (err = true)) })
</script>
{#if d}<div class="head"><p><a href="#/interets?ch=S">Tous les sénateurs</a></p><h1>{d.prenom} {d.nom}</h1><p class="lead">{d.civ === 'Mme' ? 'Sénatrice' : 'Sénateur'}, {d.dep}. Groupe {d.g}{d.com ? `, ${d.com}` : ''}{d.prof ? `. ${d.prof}` : ''}.</p></div>
<Interets h={d.hatvp} lien="https://www.hatvp.fr/le-repertoire/" /><p style="margin-top:14px;font-size:.88rem">Les votes et les débats du Sénat ne sont pas encore intégrés : seules les déclarations d'intérêts le sont.</p>
{:else if err}<div class="head"><h1>Pas de déclaration lisible</h1><p class="lead"><a href="#/interets?ch=S">Voir les sénateurs disponibles</a></p></div>{/if}
