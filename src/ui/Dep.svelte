<script>
  import { byId } from '../lib/store.svelte.js'
  import Gr from './Gr.svelte'
  let { id, photo = false } = $props()
  let x = $derived(byId[id])
</script>
{#if x}<span class="dep">{#if photo}<img src="https://www.assemblee-nationale.fr/dyn/static/tribun/17/photos/carre/{id.slice(2)}.jpg" alt="" loading="lazy" onerror={(e) => e.currentTarget.classList.add('ko')} />{/if}<a href="#/depute/{id}">{x.n}</a> <Gr g={x.g} /></span>{:else}<span class="mut">Hors Assemblée</span>{/if}
<style>
  .dep { display: inline-flex; align-items: center; gap: 7px; } a { font-weight: 550; text-decoration: none; } a:hover { text-decoration: underline; }
  img { flex: none; width: 26px; height: 26px; border-radius: 50%; object-fit: cover; background: var(--line); }  img:global(.ko) { content: linear-gradient(var(--line), var(--line)); }
</style>
