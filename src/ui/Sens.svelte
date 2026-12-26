<script>
  // Nature d'un indicateur : positif, négatif ou neutre. Le texte et la flèche disent la même chose que la couleur.
  import { K, SENS } from '../lib/classements.js'
  let { k } = $props()
  let s = $derived(SENS[K[k].pol])
</script>
<span class={['sens', s.c]} title={s.d}><i aria-hidden="true">{K[k].pol === 1 ? '▲' : K[k].pol === -1 ? '▼' : '='}</i>{s.t}</span>
<style>
  .sens { display: inline-flex; gap: 5px; align-items: center; font: 600 .74rem/1.2 var(--text); padding: 3px 8px; border-radius: 4px; white-space: nowrap; background: var(--sunk); color: var(--ink2); } i { font-style: normal; font-size: .8em; }
  .pos { color: var(--pour); background: color-mix(in srgb, var(--pour) 10%, #fff); } .neg { color: var(--contre); background: color-mix(in srgb, var(--contre) 9%, #fff); }
</style>
