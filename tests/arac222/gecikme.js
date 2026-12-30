'use strict';

// Gerçek sunucuda üç açık belge. Ön plandaki son belgenin ilk ve son tanısını bekle.
const assert = require('node:assert/strict');
const {spawn} = require('node:child_process');
const {performance} = require('node:perf_hooks');
const {ortam, belge} = require('../lsp153/duzenleyici');
const {etkinlestir, okuyucu} = require(require('node:path').resolve(
    process.env.ISTEMCI222 || process.argv[2] || 'editor/vscode-kemgu/istemci.js'));

async function olc(n) {
    const d = belge('etkin.kem'), o = ortam(d), giden = [], farklar = [];
    const satir = 'işlev main() -> tam32 { ver eksik; }';
    d.metin = ['işlev ölç() -> tam32 { ver 7; }',
        ...Array.from({length: n - 2}, (_, i) => i % 10 ? '// ölçüm' : 'işlev f' + i + '() -> tam32 { ver 8; }'),
        satir].join('\n');
    o.alan.textDocuments.unshift(...['bir.kem', 'iki.kem'].map(ad => Object.assign(belge(ad), {metin: d.metin})));
    let tamamla, p;
    o.v.languages.registerCompletionItemProvider = (_, f) => { tamamla = f; return {}; };
    o.v.CompletionItem = class { constructor(label, kind) { Object.assign(this, {label, kind}); } };
    o.v.SnippetString = class { constructor(value) { this.value = value; } };
    o.v.CompletionItemKind = {Snippet: 14, Keyword: 13};
    const bekle = () => new Promise(coz => {
        function al(u, liste) {
            if (u !== d.uri) return;
            o.olaylar.off('yayin', al);
            coz(liste.map(t => t.code));
        }
        o.olaylar.on('yayin', al);
    });
    const ilk = bekle(), bas = performance.now();
    const dur = etkinlestir(o.v, {subscriptions: []}, (...args) => {
        p = spawn(...args);
        const yaz = p.stdin.write.bind(p.stdin);
        const izle = okuyucu(m => {
            giden.push(m.method === 'textDocument/didOpen' ? m.params.textDocument.uri : m.method);
            if (m.method === 'textDocument/didChange')
                farklar.push([m.params.textDocument.version, m.params.contentChanges.length]);
        });
        p.stdin.write = veri => { izle(Buffer.from(veri)); return yaz(veri); };
        return p;
    });
    try {
        assert.deepEqual(await ilk, ['T002']);
        const ac = performance.now() - bas;
        const yer = character => ({line: n - 1, character});
        const sut = satir.indexOf('eksik');
        const sor = () => tamamla.provideCompletionItems(d, yer(sut));
        // Diğer belgelerin açılmasını da bitir.
        assert.ok((await sor()).some(x => x.label === 'ölç'));
        function yaz(a, b, text) {
            d.version++;
            const i = d.metin.lastIndexOf('\n') + 1;
            d.metin = d.metin.slice(0, i+a) + text + d.metin.slice(i+b);
            o.olaylar.emit('degis', {document: d, contentChanges: [{text, range: {start: yer(a), end: yer(b)}}]});
        }
        const tek = bekle(), tus = performance.now();
        yaz(sut+5, sut+5, 'x');
        assert.deepEqual(await tek, ['T002']);
        const gecikme = performance.now() - tus;
        const tani = bekle(), t = performance.now();
        for (const [i, harf] of [...'ölç()'].entries()) yaz(sut+i, sut+(i || 6), harf);
        assert.deepEqual(await tani, []);
        const bit = performance.now();
        const cevap = await sor(), soguk = performance.now();
        assert.ok(cevap.some(x => x.label === 'main'));
        const tekrar = await sor(), son = performance.now();
        assert.deepEqual(tekrar, cevap);
        assert.equal(await tamamla.provideCompletionItems(d, yer(sut), {isCancellationRequested: true}), undefined);
        const say = ad => giden.filter(tur => tur === 'textDocument/' + ad).length;
        const maliyet = [giden.indexOf(String(d.uri)), say('didChange'), say('completion')];
        if (!process.argv[2]) {
            assert.deepEqual(maliyet, [2, 3, 2], 'değişiklik veya tamamlama yinelendi');
            assert.equal(o.tarihce.filter(([a]) => a === 'tani').length, 5);
            assert.deepEqual(farklar, [[2, 1], [3, 1], [7, 1]], 'artımlı sürüm veya aralık yanlış');
            assert.equal(cevap.filter(x => x.insertText).length, 46);
            const sonTani = bekle();
            yaz(sut, sut+5, 'x');
            yaz(sut+1, sut+1, 'y');
            d.version++;
            d.metin = d.metin.replace('ver xy;', 'ver 7;');
            o.olaylar.emit('degis', {document: d, contentChanges: [{text: d.metin}]});
            assert.deepEqual(await sonTani, []);
            assert.deepEqual(farklar.slice(-3).map(x => x[0]), [8, 9, 10], 'ara sürüm kayboldu');
        }
        return [ac, gecikme, bit-t, soguk-bit, son-soguk];
    } finally {
        await dur();
        assert.equal(p.exitCode, 0);
        assert.deepEqual(o.hata, []);
    }
}

(async () => {
    console.log('satır · en az ms · açılış / tek tuş / beş tuş / ilk tamamlama / yineleme');
    for (const n of [100, 1000, 10000]) {
        const sure = [];
        for (let i = 0; i < 3; i++) sure.push(await olc(n));
        console.log(n, ...sure[0].map((_, j) => Math.min(...sure.map(s => s[j])).toFixed(3)));
    }
})().catch(e => { console.error(e); process.exit(1); });
