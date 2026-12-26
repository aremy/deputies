<script>
  import { T } from './tip.svelte.js'
  let w = $state(0), h = $state(0), iw = $state(0)
  let left = $derived(Math.max(6, Math.min(T.x + 14, iw - w - 8)))
  let top = $derived(T.y - h - 12 < 4 ? T.y + 18 : T.y - h - 12)
  const ferme = () => (T.on = false)
</script>
<svelte:window bind:innerWidth={iw} onscroll={ferme} onkeydown={(e) => e.key === 'Escape' && ferme()} onpointerdown={(e) => !T.n?.contains(e.target) && ferme()} />
{#if T.on && T.c}
  <div class="tip" role="status" bind:clientWidth={w} bind:clientHeight={h} style="left:{left}px;top:{top}px">
    {#if typeof T.c === 'string'}{T.c}{:else}<b>{T.c.t}</b>{#each T.c.l ?? [] as l}<div>{l}</div>{/each}{#if T.c.o}<div class="w"><b>Ce que montre le classement</b>{#each T.c.o as l}<div>{l}</div>{/each}</div>{/if}{#if T.c.w}<div class="w"><b>Pourquoi c'est utile</b>{T.c.w}</div>{/if}{/if}
  </div>
{/if}
<style>
  .tip { position: fixed; z-index: 60; pointer-events: none; background: #18233f; color: #fff; padding: 8px 11px; border-radius: 6px; font-size: .82rem; line-height: 1.4; max-width: min(350px, calc(100vw - 16px)); } b { display: block; } .w { margin-top: 7px; padding-top: 7px; border-top: 1px solid rgb(255 255 255 / .25); }
</style>
