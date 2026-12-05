import { readFile, writeFile } from 'node:fs/promises';
import { resolve } from 'node:path';

const dist = resolve('dist');
const indexPath = resolve(dist, 'index.html');
const swPath = resolve(dist, 'sw.js');
const index = await readFile(indexPath, 'utf8');
const assetPaths = [...index.matchAll(/(?:src|href)="([^"?#]+\/assets\/[^"?#]+)"/g)]
  .map(([, path]) => path)
  .filter(path => /\.(?:js|css)$/.test(path));
const precache = [...new Set(['index.html', 'manifest.json', ...assetPaths])];
const serviceWorker = await readFile(swPath, 'utf8');

if (!serviceWorker.includes('__PRECACHE_ASSETS__')) {
  throw new Error('Service worker precache placeholder was not found.');
}

await writeFile(
  swPath,
  serviceWorker.replace('__PRECACHE_ASSETS__', JSON.stringify(precache)),
  'utf8',
);
