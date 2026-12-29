'use strict';

const {test} = require('node:test');
const assert = require('node:assert/strict');
const {once} = require('node:events');
const {execFileSync} = require('node:child_process');
const fs = require('node:fs');
const path = require('node:path');
const {belge, ortam} = require('./duzenleyici');

test('VSIX giriş noktası, komşu modül ve görevler', {timeout: 15000}, async t => {
    const ana = belge('ana.kem'), yan = belge('yan.kem');
    ana.metin = 'kullan yan::{ölç};\nişlev main() -> tam32 { ver ölç(); }';
    const iyi = 'genel işlev ölç() -> tam32 { ver 0; }';
    yan.metin = iyi;
    fs.mkdirSync('build');
    for (const d of [ana, yan]) fs.writeFileSync(d.uri.fsPath, d.metin);

    const o = ortam(ana, '');
    Object.assign(require(path.resolve('extension/node_modules/vscode')), o.v);
    const uzanti = require(path.resolve('extension'));
    const tani = () => once(o.olaylar, 'tani').then(([liste]) => liste.map(t => t.code));
    let sonuc = tani();
    uzanti.activate({subscriptions: []});
    t.after(() => uzanti.deactivate());
    assert.deepEqual(await sonuc, []);
    sonuc = tani();
    o.alan.textDocuments.push(yan);
    o.olaylar.emit('ac', yan);
    assert.deepEqual(await sonuc, []);
    for (let i = 0; i < 10; i++) {
        // C153-001: kaydetme sonrasında açık tüketici de yenilenmeli.
        yan.metin = i % 2 ? iyi : iyi.replace('ölç', 'başka');
        yan.version++;
        fs.writeFileSync(yan.uri.fsPath, yan.metin);
        sonuc = tani();
        o.olaylar.emit('degis', {document: yan, contentChanges: [{text: yan.metin}]});
        assert.deepEqual(await sonuc, []);
        sonuc = tani();
        o.olaylar.emit('kaydet', yan);
        assert.deepEqual(await sonuc, i % 2 ? [] : ['T002', 'T002']);
    }
    await o.komut['kemgu.denetle']();
    await o.komut['kemgu.calistir']();
    assert.equal(o.isler.length, 2);
    for (const is of o.isler) execFileSync(is.yol, is.args, {timeout: 5000});
    assert.deepEqual(o.hata, []);
});
