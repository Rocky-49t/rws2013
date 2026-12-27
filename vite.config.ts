import { defineConfig } from 'vite';
/** Relative paths, so the game runs from any folder: GitHub Pages serves it from /<repository>/. */
export default defineConfig({ base: './', build: { target: 'es2022', assetsInlineLimit: 0, chunkSizeWarningLimit: 1600 }, worker: { format: 'es' } });
