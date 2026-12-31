'use strict';

const {test} = require('node:test');
const assert = require('node:assert/strict');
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
    // Aynı okumada iki yayın gelebilir. İkisini de bildirimden önce dinle.
    function tani(d) {
        return new Promise(coz => {
            function al(uri, liste) {
                if (String(uri) !== String(d.uri)) return;
                o.olaylar.off('yayin', al);
                coz(liste.map(t => t.code));
            }
            o.olaylar.on('yayin', al);
        });
    }
    const ilk = tani(ana);
    uzanti.activate({subscriptions: []});
    t.after(() => uzanti.deactivate());
    assert.deepEqual(await ilk, []);
    const ikisi = () => Promise.all([tani(ana), tani(yan)]);
    let sonuc = ikisi();
    o.alan.textDocuments.push(yan);
    o.olaylar.emit('ac', yan);
    assert.deepEqual(await sonuc, [[], []]);
    for (let i = 0; i < 10; i++) {
        yan.metin = i % 2 ? iyi : iyi.replace('ölç', 'başka');
        yan.version++;
        const beklenen = [i % 2 ? [] : ['T002', 'T002'], []];
        sonuc = ikisi();
        o.olaylar.emit('degis', {document: yan, contentChanges: [{text: yan.metin}]});
        assert.deepEqual(await sonuc, beklenen);
        fs.writeFileSync(yan.uri.fsPath, yan.metin);
        sonuc = ikisi();
        o.olaylar.emit('kaydet', yan);
        assert.deepEqual(await sonuc, beklenen);
    }
    await o.komut['kemgu.denetle']();
    await o.komut['kemgu.calistir']();
    assert.equal(o.isler.length, 2);
    for (const is of o.isler) execFileSync(is.yol, is.args, {timeout: 5000});
    assert.deepEqual(o.hata, []);
});
