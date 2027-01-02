<script>
  // Sigle + couleur : la couleur seule ne suffit jamais à distinguer les groupes.
  import { G, app } from '../lib/store.svelte.js'
  let { g, link = false } = $props()
  // Dans la partie Sénat, un sigle mène au groupe du Sénat.
  let base = $derived(app.route.parts[0] === 'senat' ? 'senat/groupes' : 'groupes')
</script>
{#if link}<a class="g" href="#/{base}/{g}" style="--c:{G[g]?.c ?? '#8d949a'}" title={G[g]?.n}><i></i>{g}</a>{:else}<span class="g" style="--c:{G[g]?.c ?? '#8d949a'}" title={G[g]?.n}><i></i>{g}</span>{/if}
