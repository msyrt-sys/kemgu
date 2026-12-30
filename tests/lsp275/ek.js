'use strict';

// Her tekrarda aynı ifadeler ve yeni sürüm. Gerçek LSP çağrılarını say.
const assert = require('node:assert/strict');
const {once} = require('node:events');
const {spawn} = require('node:child_process');
const {performance} = require('node:perf_hooks');
const {ortam, belge} = require('../lsp153/duzenleyici');
const {etkinlestir, okuyucu} = require(process.argv[2]);

async function olc(n) {
    const yan = belge('yan.kem'), ana = belge('ana.kem');
    yan.metin = 'genel işlev ölç() -> tam32 { ver 7; }';
    const satir = ['kullan yan::{ölç};', 'işlev f() {', ...Array(n).fill('    yazdir_tam(ölç());'), '}'];
    ana.metin = satir.join('\n');
    ana.lineAt = i => ({text: satir[i]});
    yan.lineAt = () => ({text: yan.metin});
    const {v, alan, olaylar} = ortam(yan, process.argv[3]);
    let ara, say = 0;
    v.languages.registerReferenceProvider = (_, f) => { ara = f; return {}; };
    const ilk = once(olaylar, 'tani');
    const dur = etkinlestir(v, {subscriptions: []}, (...args) => {
        const p = spawn(...args);
        const yaz = p.stdin.write.bind(p.stdin);
        const oku = okuyucu(m => { if (m.id != null) say++; });
        p.stdin.write = veri => { oku(Buffer.from(veri)); return yaz(veri); };
        return p;
    });
    try {
        assert.deepEqual(await ilk, [[]]);
        const ac = once(olaylar, 'tani');
        alan.textDocuments.push(ana);
        olaylar.emit('ac', ana);
        assert.deepEqual(await ac, [[]]);
        const yer = {line: n+1, character: satir[n+1].indexOf('ölç')};
        const deney = {
            tanım: () => v.tanim.provideDefinition(ana, yer),
            başvuru: () => ara.provideReferences(ana, yer, {includeDeclaration: true}),
            ad: () => v.ad.provideRenameEdits(ana, yer, 'uzunluk')
        };
        for (const [tur, sor] of Object.entries(deney)) {
            const sure = [], adet = [];
            for (let i = 0; i < 5; i++) {
                const bekle = once(olaylar, 'tani');
                ana.version++;
                ana.metin = satir.join('\n') + ' '.repeat(i);
                olaylar.emit('degis', {document: ana, contentChanges: [{text: ana.metin}]});
                assert.deepEqual(await bekle, [[]]);
                say = 0;
                const bas = performance.now();
                const y = await sor();
                sure.push(performance.now() - bas);
                adet.push(say);
                if (tur === 'tanım') assert.equal(String(y.uri), String(yan.uri));
                else {
                    const sonuc = y.edits || y;
                    assert.equal(sonuc.length, n+2);
                    const satirlar = sonuc.filter(x => String(x.uri) === String(ana.uri)).map(x => x.range.start.line);
                    assert.deepEqual(satirlar, [0, ...Array.from({length: n}, (_, j) => j+2)]);
                }
            }
            if (process.argv[5]) {
                const hedef = tur === 'tanım' ? [2, 1, 1, 1, 1] : [2, 2, 2, 2, 2];
                assert.deepEqual(adet, hedef, 'istek sayısı ' + tur);
            }
            sure.sort((a,b) => a-b);
            console.log(n, tur, sure[0].toFixed(3), sure[2].toFixed(3), 'ms, istek', Math.min(...adet));
        }
    } finally { await dur(); }
}

olc(Number(process.argv[4])).catch(e => { console.error(e); process.exitCode = 1; });
