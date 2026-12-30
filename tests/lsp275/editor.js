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
    let duzelt;
    v.CodeActionKind = {QuickFix: 'quickfix'};
    v.CodeAction = class {
        constructor(title, kind) { Object.assign(this, {title, kind}); }
    };
    v.languages.registerCodeActionsProvider = (_, f) => { duzelt = f; return {}; };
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
        const baslangic = await ilk;
        for (const [s, eski, yeni] of process.argv[6] === 'tanı' ? [] : require(process.argv[5])) {
            const d = dosya(process.argv[4] + '.kem', s);
            const liste = await ac(d);
            assert.ok(liste.length, s);
            const t = liste[0];
            const al = (diagnostics = liste, iptal = false) =>
                duzelt.provideCodeActions(d, t.range, {diagnostics}, {isCancellationRequested: iptal});
            const sonuc = al();
            if (eski == null) {
                assert.deepEqual(sonuc, [], 'uygunsuz düzeltme ' + s);
            } else {
                const tur = eski ? 'yazım' : 'değişken';
                assert.equal(sonuc.length, 1, tur + ' önerisi ' + s);
                assert.deepEqual(al([{...t, source: 'başka'}]), [], 'yabancı tanı');
                assert.deepEqual(al(liste, true), [], 'iptal');
                const [is] = sonuc;
                assert.equal(is.kind, 'quickfix');
                assert.deepEqual(is.diagnostics, [t]);
                assert.equal(is.edit.edits.length, 1);
                const [e] = is.edit.edits;
                assert.equal(e.uri, d.uri);
                const i = s.indexOf(eski || 'sayı =');
                const line = s.slice(0, i).split('\n').length - 1;
                const character = i - 1 - s.lastIndexOf('\n', i);
                assert.deepEqual(e.range.start, {line, character}, 'düzeltme başı ' + s);
                assert.deepEqual(e.range.end, {line, character: character + eski.length}, 'düzeltme sonu');
                assert.equal(e.text, yeni, 'düzeltme metni');
                d.version++;
                assert.deepEqual(al(), [], 'eski sürüm');
                d.metin = s.slice(0, i) + e.text + s.slice(i + eski.length);
                const temiz = once(olaylar, 'tani');
                olaylar.emit('degis', {document: d, contentChanges: [{range: e.range, text: e.text}]});
                assert.deepEqual(await temiz, [[]], d.metin);
                assert.deepEqual(al(), [], 'eski tanı');
            }
            kapat(d);
            assert.deepEqual(al(), [], 'kapalı belge');
        }
        if (process.argv[6] === 'onarım') return;
        if (!process.argv[6]) console.log('Hızlı düzeltmeler OK');
        for (const [i, x] of veri.entries()) {
            const d = i ? dosya(x.yol) : alan.textDocuments[0];
            const [t] = i ? await ac(d) : baslangic[1];
            assert.equal(t?.code, x.kod, x.ad);
            assert.deepEqual(t.range.start, x.yer, 'birinci konum ' + x.ad);
            assert.deepEqual(t.range.end, {...x.yer, character: x.yer.character + 1}, 'tanı sonu ' + x.ad);
            assert.equal(t.message, x.ileti, 'ileti ve yardım ' + x.ad);
            const ek = t.relatedInformation || [];
            assert.equal(ek.length, Number(!!x.ikinci), 'bildirim sayısı ' + x.ad);
            if (x.ikinci) {
                assert.equal(ek[0].location.uri.toString(), d.uri.toString());
                assert.deepEqual(ek[0].location.range.start, x.ikinci, 'bildirim sütunu ' + x.ad);
                assert.deepEqual(ek[0].location.range.end, x.ikinci, 'bildirim sonu ' + x.ad);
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
