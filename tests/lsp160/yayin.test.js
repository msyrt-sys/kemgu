'use strict';

const {test} = require('node:test');
const assert = require('node:assert/strict');
const {spawn} = require('node:child_process');
const {once} = require('node:events');
const fs = require('node:fs');
const path = require('node:path');
const {ortam, belge} = require('../lsp153/duzenleyici');
const {etkinlestir, okuyucu} = require('../../editor/vscode-kemgu/istemci');

const iyi = 'genel işlev ölç() -> tam32 { ver 7; }';
const bozuk = iyi.replace('ölç', 'başka');
const ana = 'kullan yan::{ölç};\nişlev main() -> tam32 { ver ölç(); }';

test('30 açık belge, kaydedilmemiş modül, iki hızlı değişiklik ve yeniden başlama',
    {timeout: 12000}, async t => {
    const dizin = fs.mkdtempSync(path.resolve('build/ölçü 160-'));
    t.after(() => fs.rmSync(dizin, {recursive: true, force: true}));
    function dosya(ad, metin) {
        const d = belge(path.join(dizin, ad + '.kem'));
        fs.writeFileSync(d.uri.fsPath, metin);
        d.metin = metin;
        return d;
    }
    const yan = dosya('yan', iyi), ara = dosya('ara', 'genel kullan yan::{ölç};');
    const dogru = dosya('ana', ana), dolayli = dosya('öteki', ana.replace('yan', 'ara'));
    const o = ortam(yan), belgeler = o.alan.textDocuments;
    const son = dosya('sınır', iyi + '\nişlev main() -> tam32 { ver ölç(); }');
    belgeler.push(ara, dogru, dolayli, son);
    while (belgeler.length < 30) belgeler.push(dosya('ilgisiz' + belgeler.length, iyi));

    const giden = [], yayinlar = [], tanilar = new Map(), surecler = [];
    const koleksiyon = o.v.languages.createDiagnosticCollection();
    o.v.languages.createDiagnosticCollection = () => ({
        ...koleksiyon,
        set(u, liste) {
            const kodlar = liste.map(t => t.code);
            tanilar.set(String(u), kodlar);
            if (String(u) === String(dogru.uri)) yayinlar.push(kodlar);
        },
        delete(u) { tanilar.delete(String(u)); },
        clear() { tanilar.clear(); }
    });
    const dur = etkinlestir(o.v, {subscriptions: []}, (...args) => {
        const p = spawn(...args);
        surecler.push(p);
        const yaz = p.stdin.write.bind(p.stdin);
        const izle = okuyucu(m => {
            giden.push(m);
            if (m.method === 'textDocument/didOpen' &&
                m.params.textDocument.uri === String(belgeler.at(-1).uri)) o.olaylar.emit('hazir');
        });
        p.stdin.write = veri => { izle(Buffer.from(veri)); return yaz(veri); };
        return p;
    });
    t.after(dur);
    // Sunucu sırayla işler. Tanım yanıtı gelince önceki bütün yayınlar okunmuştur.
    async function sinir(adet = 30) {
        const yer = await o.v.tanim.provideDefinition(son, {line: 1, character: ana.split('\n')[1].indexOf('ölç')});
        assert.ok(yer);
        assert.equal(tanilar.size, adet);
        assert.deepEqual(o.hata, []);
    }
    function degis(d, metin) {
        d.version++;
        d.metin = metin;
        o.olaylar.emit('degis', {document: d, contentChanges: [{text: metin}]});
    }
    function bekle(d, kodlar) {
        assert.deepEqual(tanilar.get(String(d.uri)), kodlar, path.basename(d.uri.fsPath) + ' tanıları');
    }
    await once(o.olaylar, 'hazir');
    await sinir();
    for (const d of belgeler) bekle(d, []);
    const bas = giden.length;
    degis(yan, bozuk);
    await sinir();
    assert.equal(fs.readFileSync(yan.uri.fsPath, 'utf8'), iyi);
    bekle(dogru, ['T002', 'T002']);
    bekle(ara, ['T002']);
    bekle(dolayli, ['T002']);
    for (const d of belgeler.slice(4)) bekle(d, []);

    // Komşunun yayını, hemen arkasından değişen tüketicinin yanıtını tüketmesin.
    yayinlar.length = 0;
    degis(yan, iyi);
    degis(dogru, ana.replace('ver ölç()', 'ver eksik'));
    await sinir();
    assert.deepEqual(yayinlar, [['T002']], 'eski tüketici yayını yeni düzenlemeye karıştı');
    bekle(dogru, ['T002']);
    bekle(ara, []);
    bekle(dolayli, []);
    degis(dogru, ana);
    degis(yan, bozuk);
    await sinir();
    bekle(dogru, ['T002', 'T002']);
    bekle(dolayli, ['T002']);
    fs.writeFileSync(yan.uri.fsPath, yan.metin);
    o.olaylar.emit('kaydet', yan);
    await sinir();
    bekle(dogru, ['T002', 'T002']);
    // Araya sorgu sokmadan iki belgenin yüz sürümünü sırala.
    for (let i = 0; i < 50; i++) {
        degis(yan, i % 2 ? iyi : bozuk);
        degis(dogru, i % 2 ? ana : ana.replace('ver ölç()', 'ver eksik'));
    }
    await sinir();
    for (const d of belgeler) bekle(d, []);
    const trafik = giden.slice(bas).filter(m => !m.id);
    assert.equal(trafik.filter(m => m.method === 'textDocument/didChange').length, 105);
    assert.deepEqual(trafik.filter(m => /did(Open|Close)$/.test(m.method)), []);
    assert.deepEqual(trafik.filter(m => m.method === 'textDocument/didSave').map(m => m.params),
        [{textDocument: {uri: String(yan.uri)}, text: bozuk}]);

    degis(yan, iyi + ' ');
    const hazir = once(o.olaylar, 'hazir');
    surecler[0].kill('SIGKILL');
    await hazir;
    await sinir();
    assert.equal(surecler.length, 2);
    assert.equal(giden.filter(m => m.method === 'textDocument/didOpen').length, 60);
    for (const d of belgeler) bekle(d, []);
    degis(yan, bozuk);
    await sinir();
    bekle(dolayli, ['T002']);

    // Silme ve yeniden yaratma gerçek dosya olaylarıdır. Silme sırasında
    // açık kalan tampon, tekrar kaydedilene kadar sunucuya dönmemeli.
    fs.unlinkSync(yan.uri.fsPath);
    o.olaylar.emit('sil', {files: [yan.uri]});
    degis(yan, iyi);
    await sinir(29);
    assert.equal(tanilar.has(String(yan.uri)), false);
    assert.equal(tanilar.get(String(dogru.uri))[0], 'T040');
    fs.writeFileSync(yan.uri.fsPath, yan.metin);
    o.olaylar.emit('kaydet', yan);
    await sinir();
    for (const d of belgeler) bekle(d, []);
});
