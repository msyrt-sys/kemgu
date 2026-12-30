'use strict';

const assert = require('node:assert/strict');
const {spawn} = require('node:child_process');
const {once} = require('node:events');
const {readFileSync} = require('node:fs');
const {ortam, belge} = require('../lsp153/duzenleyici');
const {etkinlestir} = require(process.argv[2]);
const veri = require(process.argv[4]);

function dosya(yol, metin = readFileSync(yol, 'utf8')) {
    const d = belge(yol);
    d.metin = metin;
    d.lineAt = i => ({text: d.metin.split(/\r?\n/)[i]});
    Object.defineProperty(d, 'lineCount', {get: () => d.metin.split('\n').length});
    return d;
}

async function dene() {
    const o = ortam(dosya(veri[0].yol), process.argv[3]);
    const {v, alan, olaylar} = o;
    v.DiagnosticRelatedInformation = class {
        constructor(location, message) { Object.assign(this, {location, message}); }
    };
    const ilk = once(olaylar, 'yayin');
    const dur = etkinlestir(v, {subscriptions: []}, spawn);
    async function ac(d) {
        const sonuc = once(olaylar, 'yayin');
        alan.textDocuments.push(d);
        olaylar.emit('ac', d);
        const [uri, liste] = await sonuc;
        assert.equal(uri.toString(), d.uri.toString());
        return liste;
    }
    function kapat(d) {
        d.isClosed = true;
        alan.textDocuments.splice(alan.textDocuments.indexOf(d), 1);
        olaylar.emit('kapat', d);
    }
    try {
        for (const [i, x] of veri.entries()) {
            const d = i ? dosya(x.yol) : alan.textDocuments[0];
            const [t] = i ? await ac(d) : (await ilk)[1];
            assert.equal(t?.code, x.kod, x.ad);
            assert.deepEqual(t.range.start, x.yer, 'birinci konum ' + x.ad);
            assert.equal(t.message, x.ileti, 'ileti ve yardım ' + x.ad);
            const ek = t.relatedInformation || [];
            assert.equal(ek.length, Number(!!x.ikinci), 'bildirim sayısı ' + x.ad);
            if (x.ikinci) {
                assert.equal(ek[0].location.uri.toString(), d.uri.toString());
                assert.deepEqual(ek[0].location.range.start, x.ikinci, 'bildirim sütunu ' + x.ad);
            }
            // Modülün hatası ana dosyaya yapıştırılmamalı.
            if (x.yol !== x.ana) {
                const ana = dosya(x.ana);
                assert.deepEqual((await ac(ana)).map(t => t.code), ['T016']);
                kapat(ana);
            }
            kapat(d);
        }
        console.log('264 ret, 17 bildirim, 12 yardım OK');
        assert.deepEqual(o.hata, []);
    } finally {
        await dur();
    }
}

dene().catch(e => { console.error(e); process.exitCode = 1; });
