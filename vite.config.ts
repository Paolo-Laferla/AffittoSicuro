import { svelte } from '@sveltejs/vite-plugin-svelte'
import { defineConfig } from 'vite'

// https://vite.dev/config/
export default defineConfig({
  plugins: [svelte()],
  // GitHub Pages serves the site at /AffittoSicuro/, so built links must start there.
  base: '/AffittoSicuro/',
})
