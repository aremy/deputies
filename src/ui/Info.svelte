<script>
  // Petit « ? » d'aide : survol, doigt ou clavier. a = clé du glossaire, k = clé d'indicateur, c = contenu libre.
  import { tip } from './tip.svelte.js'
  import { contenu } from '../lib/aide.js'
  let { a = null, k = null, c = null } = $props()
  let x = $derived(contenu({ a, k, c }))
</script>
<button type="button" class="info" aria-label="{x.t} : {[...x.l, ...(x.o ?? []), x.w ?? ''].join(' ')}" {@attach tip(x)}>?</button>
<style>
  .info { position: relative; display: inline-grid; place-items: center; width: 17px; height: 17px; padding: 0; border: 1px solid currentColor; border-radius: 50%; background: none; color: inherit; opacity: .6; font: 600 11px/1 var(--text); cursor: help; vertical-align: middle; }
  .info:hover, .info:focus-visible { opacity: 1; } .info::after { content: ''; position: absolute; inset: -9px; }
</style>
