<script>
  // Sigle + couleur : la couleur seule ne suffit jamais à distinguer les groupes.
  import { G } from '../lib/store.svelte.js'
  let { g, link = false } = $props()
</script>
{#if link}<a class="g" href="#/groupes/{g}" style="--c:{G[g]?.c ?? '#8d949a'}" title={G[g]?.n}><i></i>{g}</a>{:else}<span class="g" style="--c:{G[g]?.c ?? '#8d949a'}" title={G[g]?.n}><i></i>{g}</span>{/if}
