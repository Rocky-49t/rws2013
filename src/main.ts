import '@fontsource/caveat/latin-600.css'; import '@fontsource/patrick-hand/latin-400.css'; import '@fontsource/barlow-condensed/latin-500.css'; import '@fontsource/barlow-condensed/latin-600.css'; import '@fontsource/barlow-condensed/latin-700.css'; import '@fontsource/saira-condensed/latin-600.css'; import '@fontsource/saira-condensed/latin-700.css'; import '@fontsource/share-tech-mono/latin-400.css'; import '@fontsource/cinzel/latin-700.css'; import '@fontsource/reem-kufi/arabic-600.css'; import '@fontsource/reem-kufi/latin-500.css';
import './ui/style.css';
import { App } from './game/app';
import { load } from './game/store';
import { MISSIONS } from './missions'; import { SKIRMISH } from './missions/sk';
load(); const $ = (id: string) => document.getElementById(id)!; const boot = $('boot');
const test = document.createElement('canvas').getContext('webgl2');
if (!test) boot.textContent = 'This game needs WebGL 2. Turn on hardware acceleration in your browser settings, then reload.';
else {
  test.getExtension('WEBGL_lose_context')?.loseContext(); const app = new App($('view') as HTMLCanvasElement, $('ui')); (window as unknown as { app: App }).app = app; boot.remove(); app.start();
  // ?m=c1&stage=2 jumps straight into a mission, unscored. Handy for testing on a new computer.
  const q = new URLSearchParams(location.search), m = MISSIONS[q.get('m') ?? ''] ?? SKIRMISH[q.get('m') ?? '']; if (q.has('auto')) app.auto = true; app.menu.gate(() => { void app.audio.start().catch(e => console.warn(e)); if (m) void app.play(m, null, +(q.get('stage') ?? 0)); else app.menu.title(); }); if (q.has('auto')) { if (m) void app.play(m, null, +(q.get('stage') ?? 0)); else app.menu.title(); }
}
