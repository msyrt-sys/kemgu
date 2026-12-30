'use strict';

const assert = require('node:assert/strict');
const path = require('node:path');
const {spawn} = require('node:child_process');
const {ortam, belge} = require('../lsp153/duzenleyici');
const {etkinlestir} = require(process.argv[2]);

function konum(d, i) {
    const on = d.metin.slice(0, i).split('\n');
    return {line: on.length - 1, character: on.at(-1).length};
}

function dosya(ad, metin) {
    const d = belge(path.join(process.argv[4], ad + '.kem'));
    d.metin = metin;
    d.lineAt = i => ({text: d.metin.split('\n')[i]});
    return d;
}

function yer(d, i) {
    return {uri: String(d.uri), start: konum(d, i), end: konum(d, i + 'ölç'.length)};
}

const duz = x => ({uri: String(x.uri), start: x.range.start, end: x.range.end});
const sirala = liste => liste.map(x => JSON.stringify(x)).sort();

async function dene() {
    const yan = dosya('yan', 'genel işlev ölç() -> tam32 { ver 7; }');
    const a = dosya('bir', 'kullan yan; işlev f() -> tam32 { yazdir("😀 ölç"); ver yan::ölç(); }');
    const b = dosya('iki', 'kullan yan::{ölç};\n// ölç()\nişlev t(ölç: işlev() -> tam32) -> tam32 { ver ölç(); }\n' +
        'işlev x() -> tam32 { değişken a = ölç; ver a(); }\nişlev g() -> tam32 { ver ölç(); }');
    const c = dosya('üç', 'işlev ölç() -> tam32 { ver 5; }');
    const o = ortam(yan, process.argv[3]);
    const {v, alan, olaylar} = o;
    let ara;
    v.languages.registerReferenceProvider = (_, f) => { ara = f; return {}; };
    const bekle = d => new Promise(coz => {
        function al(u, liste) {
            if (String(u) !== String(d.uri)) return;
            olaylar.off('yayin', al);
            coz(liste);
        }
        olaylar.on('yayin', al);
    });
    const ilk = bekle(yan);
    const dur = etkinlestir(v, {subscriptions: []}, spawn);
    try {
        assert.deepEqual(await ilk, []);
        for (const d of [a, b, c]) {
            alan.textDocuments.push(d);
            const cevap = bekle(d);
            olaylar.emit('ac', d);
            assert.deepEqual(await cevap, []);
        }
        const hedef = yer(yan, yan.metin.indexOf('ölç'));
        const liste = [hedef, yer(a, a.metin.lastIndexOf('ölç')),
            yer(b, b.metin.indexOf('ölç')), yer(b, b.metin.indexOf('ölç;')),
            yer(b, b.metin.lastIndexOf('ölç'))];
        const parcalar = new Map();
        const secim = await v.tanim.provideDefinition(b, liste[2].start);
        assert.deepEqual(secim && duz(secim), hedef, 'seçmeli tanım');
        for (const d of [yan, a, b]) {
            const p = konum(d, d.metin.lastIndexOf('ölç'));
            const t = await v.tanim.provideDefinition(d, p);
            assert.deepEqual(t && duz(t), hedef, 'çok dosyalı tanım');
            for (const dahil of [true, false]) {
                const r = await ara.provideReferences(d, p, {includeDeclaration: dahil});
                assert.deepEqual(sirala(r.map(duz)), sirala(liste.slice(dahil ? 0 : 1)), 'başvuru kümesi');
            }
            const yama = await v.ad.provideRenameEdits(d, p, 'uzunluk');
            assert.deepEqual(sirala(yama.edits.map(duz)), sirala(liste), 'adlandırma kümesi');
            for (const e of yama.edits) assert.equal(e.text, 'uzunluk');
            parcalar.set(d, yama.edits.filter(e => String(e.uri) === String(d.uri)));
        }
        const p = liste[1].start;
        await assert.rejects(v.ad.provideRenameEdits(a, p, 'g'), /tüketici/, 'çakışan ad');
        const gec = v.ad.provideRenameEdits(a, p, 'yeni');
        b.version++;
        b.metin += '\n// değişti';
        const yanit = bekle(b);
        olaylar.emit('degis', {document: b, contentChanges: [{text: b.metin}]});
        assert.equal(await gec, undefined, 'başka belge değişti');
        assert.deepEqual(await yanit, []);
        // Son metinleri tüketicilerden başlayarak uygula, son yayında üçü de temiz.
        for (const d of [b, a, yan]) {
            const satir = d.metin.split('\n');
            for (const e of parcalar.get(d).reverse()) {
                const {start, end} = e.range;
                const s = satir[start.line];
                satir[start.line] = s.slice(0, start.character) + e.text + s.slice(end.character);
            }
            d.metin = satir.join('\n');
            d.version++;
            const beklenen = (d === yan ? [a, b, yan] : [d]).map(bekle);
            olaylar.emit('degis', {document: d, contentChanges: [{text: d.metin}]});
            const cevaplar = await Promise.all(beklenen);
            if (d === yan) assert.deepEqual(cevaplar, [[], [], []]);
        }
        console.log('Çok dosyalı tanım, başvuru ve adlandırma OK');
    } finally {
        await dur();
    }
}

dene().catch(e => { console.error(e); process.exitCode = 1; });
