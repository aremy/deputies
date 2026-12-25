<script>
  // Terme expliqué, souligné en pointillé : pour les en-têtes et les libellés où un « ? » prendrait trop de place.
  import { tip } from './tip.svelte.js'
  import { contenu } from '../lib/aide.js'
  let { a = null, k = null, c = null, children } = $props()
  let x = $derived(contenu({ a, k, c }))
</script>
<button type="button" class="mot" {@attach tip(x)}>{@render children()}</button>
<style>.mot { border: 0; background: none; padding: 0; color: inherit; font: inherit; text-align: inherit; cursor: help; text-decoration: underline dotted; text-decoration-thickness: 1px; text-underline-offset: 3px; }</style>
