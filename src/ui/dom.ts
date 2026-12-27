type Kid = Node | string | null | undefined | false;
/** Small helper for building page elements: el('div.box', {onclick}, 'text', child). */
export function el<K extends keyof HTMLElementTagNameMap = 'div'>(sel: string, props: Record<string, unknown> | null = null, ...kids: (Kid | Kid[])[]): HTMLElementTagNameMap[K] {
  const [tag, ...cls] = sel.split('.'); const e = document.createElement(tag || 'div'); if (cls.length) e.className = cls.join(' '); for (const k in props) { const v = props[k]; if (k === 'style') e.setAttribute('style', String(v)); else if (k === 'html') e.innerHTML = String(v); else if (k.startsWith('on') || k in e && typeof v !== 'string') (e as any)[k] = v; else e.setAttribute(k, String(v)); } for (const c of kids.flat()) if (c || c === '') e.append(c as Node | string); return e as HTMLElementTagNameMap[K];
}
/** Only touches the page when the text really changed. */
export function txt(e: HTMLElement, s: string) { if ((e as any)._t !== s) { (e as any)._t = s; e.textContent = s; } }
export function vis(e: HTMLElement, on: boolean) { if ((e as any)._v !== on) { (e as any)._v = on; e.style.display = on ? '' : 'none'; } }
export function cls(e: HTMLElement, c: string, on: boolean) { const k = '_c' + c; if ((e as any)[k] !== on) { (e as any)[k] = on; e.classList.toggle(c, on); } }
export function css(e: HTMLElement, p: string, v: string) { const k = '_s' + p; if ((e as any)[k] !== v) { (e as any)[k] = v; e.style.setProperty(p, v); } }
export const time = (s: number) => `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, '0')}`;
export const num = (n: number) => Math.round(n).toLocaleString('en-US');
