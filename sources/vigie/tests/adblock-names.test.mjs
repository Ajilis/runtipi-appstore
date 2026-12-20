// Les bloqueurs de publicité (uBlock Origin, AdGuard… avec les listes « réseaux sociaux » AdGuard Social Media
// ou Fanboy Social) masquent sur tous les sites les blocs nommés .share-panel, .share-top, .share-list…
// Vigie 1.8.2 et avant : le bandeau et la section Partage du détail d'un avoir disparaissaient dans ces navigateurs.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';

const read = (f) => readFileSync(new URL(`../web/${f}`, import.meta.url), 'utf8');

test("aucun nom de bloc de l'interface ne ressemble à ceux que masquent les bloqueurs de publicité", () => {
  const names = new Set();
  for (const src of [read('app.js'), read('index.html')]) {
    for (const m of src.matchAll(/\b(?:class|id)="([^"]*)"/g)) for (const n of m[1].split(/\s+/)) if (/^[a-z][\w-]*$/i.test(n)) names.add(n);
    for (const m of src.matchAll(/classList\.(?:add|remove|toggle)\('([\w-]+)'/g)) names.add(m[1]);
    for (const m of src.matchAll(/['"`][.#]([a-z][\w-]*)/gi)) names.add(m[1]);
  }
  for (const m of read('app.css').matchAll(/[.#]([a-z][\w-]*)/gi)) names.add(m[1]);
  const risky = [...names].filter((n) => /share|social|sponsor|advert|(^|-)ads?(-|$)/i.test(n)).sort();
  assert.deepEqual(risky, [], `noms à renommer : ${risky.join(', ')}`);
});
