// Opens a page of this repo in headless Chromium, with three.js served from node_modules instead of the CDN,
// so the tools give the same result offline. First time: npm install && npx playwright install chromium
import { chromium } from 'playwright';
import { readFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

export const root = join(dirname(fileURLToPath(import.meta.url)), '..');
const three = (p) => readFileSync(join(root, 'node_modules/three', p), 'utf8');

export async function openPage(file = 'index.html') {
  const [name, hash] = file.split('#');
  const browser = await chromium.launch({
    executablePath: process.env.CHROME || undefined, // CHROME=/path/to/chrome uses a browser you already have
    args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'],
  });
  const page = await browser.newPage({ viewport: { width: 1600, height: 900 } });
  const errors = [];
  page.on('pageerror', (e) => errors.push(e.message));
  page.on('console', (m) => { if (m.type() === 'error' && !/Failed to load resource/.test(m.text())) errors.push(m.text()); });
  await page.route(/^https?:/, (route) => {
    const url = route.request().url();
    const js = (body) => route.fulfill({ contentType: 'text/javascript', body });
    if (url.endsWith('/three.min.js')) return js(three('build/three.min.js'));
    if (url.endsWith('/OrbitControls.js')) return js(three('examples/js/controls/OrbitControls.js'));
    if (process.env.ONLINE) return route.continue(); // ONLINE=1: also load the web fonts (boat name lettering)
    return route.abort();
  });
  await page.goto(pathToFileURL(join(root, name)).href + (hash ? `#${hash}` : ''));
  await page.waitForTimeout(1500);
  return { browser, page, errors };
}
