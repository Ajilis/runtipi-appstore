// Fichiers de l'interface sous /v/<version>/ (1.8.2) : un cache placé devant Vigie qui ignore les paramètres
// d'adresse (?v=…) ne doit plus pouvoir resservir l'ancien code après une mise à jour.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { startServer } from './helpers.mjs';

test('la page charge son code par un chemin propre à la version, figé pour cette version seulement', async () => {
  const srv = await startServer({ VERSION: '9.9.9' });
  try {
    const page = await (await fetch(srv.base + '/')).text();
    for (const f of ['app.js', 'app.css', 'icons.js', 'icon.svg']) assert.ok(page.includes(`/v/9.9.9/${f}`), f);
    assert.ok(!/\?v=/.test(page), 'plus de numéro en paramètre dans la page');

    const js = await fetch(srv.base + '/v/9.9.9/app.js');
    assert.equal(js.status, 200);
    assert.equal(js.headers.get('cache-control'), 'public, max-age=31536000, immutable');
    assert.equal(await js.text(), readFileSync(new URL('../web/app.js', import.meta.url), 'utf8'));

    // Page restée ouverte pendant une mise à jour : le fichier actuel, jamais gardé en cache sous l'ancien numéro.
    const old = await fetch(srv.base + '/v/1.0.0/app.js');
    assert.equal(old.status, 200);
    assert.equal(old.headers.get('cache-control'), 'no-store');

    // Ancienne adresse avec ?v= : plus jamais figée, puisqu'un cache peut ignorer le paramètre.
    const legacy = await fetch(srv.base + '/app.js?v=9.9.9');
    assert.equal(legacy.headers.get('cache-control'), 'no-cache');

    // Seuls les fichiers de l'interface sont servis sous /v/ ; la page et le service worker ne le sont pas.
    for (const p of ['/v/9.9.9/index.html', '/v/9.9.9/sw.js', '/v/9.9.9/fonts/PublicSans-Regular.woff2', '/v/9.9.9/../app.js']) {
      const r = await fetch(srv.base + p);
      assert.notEqual(r.headers.get('cache-control'), 'public, max-age=31536000, immutable', p);
    }
    assert.equal((await fetch(srv.base + '/v/9.9.9/institutions.json')).status, 200);

    // Le service worker met en cache les mêmes adresses que la page.
    const sw = await (await fetch(srv.base + '/sw.js')).text();
    for (const f of ['app.js', 'app.css', 'icons.js', 'institutions.json', 'icon.svg']) assert.ok(sw.includes(`/v/\${VERSION}/${f}`) || sw.includes(`/v/9.9.9/${f}`), f);
    // Polices : chemin absolu dans la feuille de style, qui n'est plus à la racine.
    const css = await (await fetch(srv.base + '/v/9.9.9/app.css')).text();
    assert.ok(!/url\('fonts\//.test(css));
    assert.equal((await fetch(srv.base + '/fonts/PublicSans-Regular.woff2')).status, 200);
  } finally { await srv.stop(); }
});
