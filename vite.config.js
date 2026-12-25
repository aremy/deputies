import { svelte } from '@sveltejs/vite-plugin-svelte'

// base relative : le site marche à la racine d'un domaine comme dans un sous-dossier (GitHub Pages).
export default { base: './', plugins: [svelte()], build: { chunkSizeWarningLimit: 700 } }
