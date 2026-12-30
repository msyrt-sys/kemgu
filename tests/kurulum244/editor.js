'use strict';

// VSIX içindeki istemciyi geçici evdeki gerçek başlatıcı ile çalıştır.
const assert = require('node:assert/strict');
const {spawn} = require('node:child_process');
const {once} = require('node:events');
const {belge, ortam} = require('../lsp153/duzenleyici');
const {etkinlestir} = require(process.argv[2]);

async function dene() {
    const d = belge();
    const o = ortam(d, '');
    const ilk = once(o.olaylar, 'tani');
    const dur = etkinlestir(o.v, {subscriptions: []}, (yol, args, ayar) => {
        assert.equal(yol, process.argv[3]);
        assert.deepEqual(args, ['--lsp']);
        return spawn(yol, args, ayar);
    });
    try {
        const [[tani]] = await ilk;
        assert.equal(tani.code, 'T002');
        assert.equal(tani.range.start.character, d.metin.indexOf('şey'));
        const temiz = once(o.olaylar, 'tani');
        d.metin = d.metin.replace('şey', '7');
        d.version++;
        o.olaylar.emit('degis', {document: d, contentChanges: [{text: d.metin}]});
        assert.deepEqual(await temiz, [[]]);
        assert.deepEqual(o.hata, []);
        console.log('T002');
    } finally {
        await dur();
    }
}

dene().catch(hata => {
    console.error(hata);
    process.exitCode = 1;
});
