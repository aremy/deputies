<script>
  // Nom d'un sénateur, lien vers sa fiche et groupe.
  import { sid, url } from './senat.svelte.js'
  import Gr from '../ui/Gr.svelte'
  let { id, photo = false } = $props()
  let x = $derived(sid[id])
</script>
{#if x}<span class="sen">{#if photo}<img src={url.photo(x)} alt="" loading="lazy" onerror={(e) => e.currentTarget.classList.add('ko')} />{/if}<a href="#/senat/senateur/{id}">{x.n}</a> <Gr g={x.g} /></span>{/if}
<style>
  .sen { display: inline-flex; align-items: center; gap: 7px; } a { font-weight: 550; text-decoration: none; } a:hover { text-decoration: underline; }
  img { flex: none; width: 26px; height: 26px; border-radius: 50%; object-fit: cover; background: var(--line); } img:global(.ko) { content: linear-gradient(var(--line), var(--line)); }
</style>
