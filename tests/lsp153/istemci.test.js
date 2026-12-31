'use strict';

const {test} = require('node:test');
const assert = require('node:assert/strict');
const {spawn} = require('node:child_process');
const {EventEmitter, once} = require('node:events');
const duzenleyici = require('./duzenleyici');
const {belge, kaynak, yol} = duzenleyici;
const {etkinlestir, okuyucu} = require('../../editor/vscode-kemgu/istemci');

const olay = () => new Promise(coz => setImmediate(coz));
const konum = character => ({line: 0, character});
const aralik = (a, b) => ({start: konum(a), end: konum(b)});
function ortam(d, program) {
    const o = duzenleyici.ortam(d, program);
    o.basla = calistir => etkinlestir(o.v, {subscriptions: []}, calistir);
    return o;
}

function paket(m) {
    const b = Buffer.from(JSON.stringify(m));
    return Buffer.concat([Buffer.from('Content-Length: ' + b.length + '\r\n\r\n'), b]);
}

function sahte(textDocumentSync = 2) {
    const p = new EventEmitter();
    p.pid = 1;
    p.exitCode = null;
    p.stdin = new EventEmitter();
    p.stdout = new EventEmitter();
    p.yaz = m => p.stdout.emit('data', paket(m));
    p.gelen = [];
    p.kill = sinyal => { p.sinyal = sinyal; p.emit('close', null); };
    p.stdin.end = () => p.emit('close', 0);
    const oku = okuyucu(m => {
        p.gelen.push(m);
        if (m.method === 'initialize') p.yaz({id: m.id, result: {capabilities: {definitionProvider: true, textDocumentSync}}});
        if (m.method === 'shutdown' && !p.asili) p.yaz({id: m.id, result: null});
    });
    p.stdin.write = veri => oku(Buffer.from(veri));
    p.tani = (d, diagnostics, version) => p.yaz({method: 'textDocument/publishDiagnostics',
        params: {uri: d.uri.toString(), diagnostics, version}});
    return p;
}

test('parçalı UTF-8 ve peş peşe iki ileti', () => {
    const sonuc = [], oku = okuyucu(m => sonuc.push(m));
    const a = paket({ad: 'çağrı😀'});
    for (const b of a.subarray(0, -1)) oku(Buffer.from([b]));
    oku(Buffer.concat([a.subarray(-1), a]));
    assert.deepEqual(sonuc, [{ad: 'çağrı😀'}, {ad: 'çağrı😀'}]);
    assert.throws(() => oku(Buffer.from('X: 1\r\n\r\nx')), /boyu/);
});

test('gerçek sunucuda tanı, düzeltme, tanım, ad ve temiz kapanış', {timeout: 8000}, async t => {
    const d = belge(), o = ortam(d);
    let p;
    const ilk = once(o.olaylar, 'tani');
    const dur = o.basla((...args) => p = spawn(...args));
    t.after(dur);
    const [[tani]] = await ilk;
    const i = kaynak.indexOf('şey');
    assert.equal(tani.code, 'T002');
    assert.equal(tani.severity, 0);
    assert.deepEqual(tani.range.start, konum(i));
    assert.deepEqual(tani.range.end, konum(i+1));
    d.metin = kaynak.replace('şey', '7');
    d.version++;
    const temiz = once(o.olaylar, 'tani');
    o.olaylar.emit('degis', {document: d, contentChanges: [{range: aralik(i, i+3), text: '7'}]});
    assert.deepEqual(await temiz, [[]]);
    d.metin = 'işlev ölç() -> tam32 { ver 7; }\n' + kaynak.replace('şey', 'ölç()');
    d.version++;
    const coklu = once(o.olaylar, 'tani');
    o.olaylar.emit('degis', {document: d, contentChanges: [{text: 'a'}, {text: 'b'}]});
    assert.deepEqual(await coklu, [[]]);
    const imlec = {line: 1, character: i};
    const yer = await o.v.tanim.provideDefinition(d, imlec);
    assert.equal(yer.uri.toString(), d.uri.toString());
    assert.deepEqual(yer.range.start, konum(d.metin.indexOf('ölç')));
    const yama = await o.v.ad.provideRenameEdits(d, imlec, 'sayı');
    assert.deepEqual(yama.edits.map(e => e.range.start), [yer.range.start, imlec]);
    for (const e of yama.edits) {
        assert.equal(e.text, 'sayı');
        assert.equal(e.uri.toString(), d.uri.toString());
    }
    await assert.rejects(o.v.ad.provideRenameEdits(d, imlec, 'main'));
    await dur();
    assert.equal(p.exitCode, 0);
    assert.deepEqual(o.hata, []);
});

test('sürümsüz eski tanı, sürüm uyuşmazlığı, kapanma ve aynı URI', async () => {
    const d = belge(), o = ortam(d), p = sahte();
    const dur = o.basla(() => p);
    await olay();
    const tani = [{message: 'eski', code: 'T002', range: aralik(1, 2)}];
    const degis = () => {
        d.version++;
        o.olaylar.emit('degis', {document: d, contentChanges: [{range: aralik(1, 2), text: 'İ'}]});
    };
    degis();
    assert.deepEqual(p.gelen.at(-1).params.contentChanges, [{range: aralik(1, 2), text: 'İ'}]);
    p.tani(d, tani);
    p.tani(d, []);
    degis();
    p.tani(d, tani, d.version-1);
    const yanit = o.v.tanim.provideDefinition(d, konum(1));
    const id = p.gelen.at(-1).id;
    degis();
    p.yaz({id, result: {uri: d.uri.toString(), range: aralik(1, 2)}});
    assert.equal(await yanit, undefined);
    d.isClosed = true;
    o.olaylar.emit('kapat', d);
    assert.deepEqual(o.tarihce.at(-1), ['sil', d.uri]);
    const yeni = belge();
    o.olaylar.emit('ac', yeni);
    p.tani(d, tani);
    p.tani(d, []);
    p.tani(yeni, []);
    assert.deepEqual(o.tarihce.filter(s => s[0] === 'tani'), [['tani', []], ['tani', []]]);
    o.alan.textDocuments = [yeni];
    const onceki = p.gelen.length;
    o.olaylar.emit('kaydet', yeni);
    assert.deepEqual(p.gelen.slice(onceki), []);
    p.tani(yeni, tani);
    assert.equal(o.tarihce.at(-1)[1][0].code, 'T002');
    await dur();
    assert.deepEqual(p.gelen.slice(-2).map(m => m.method), ['shutdown', 'exit']);
});

test('düşme sonrası açık belgeler, en çok iki yeniden başlatma', async () => {
    const o = ortam(belge()), liste = [];
    const dur = o.basla(() => { const p = sahte(); liste.push(p); return p; });
    for (let i = 0; i < 3; i++) {
        await olay();
        const p = liste[i];
        assert.equal(p.gelen.at(-1).method, 'textDocument/didOpen');
        p.exitCode = 1;
        p.emit('close', 1);
    }
    assert.equal(liste.length, 3);
    assert.equal(o.hata.length, 1);
    assert.equal(o.tarihce.filter(s => s[0] === 'temizle').length, 3);
    await dur();
});

test('asılı shutdown ve exit bekleyişi sınırlı', {timeout: 4000}, async () => {
    for (const asili of [true, false]) {
        const o = ortam(belge()), p = sahte();
        p.asili = asili;
        p.stdin.end = () => {};
        const dur = o.basla(() => p);
        await olay();
        await dur();
        assert.equal(p.sinyal, 'SIGKILL');
        assert.deepEqual(o.hata, []);
    }
});

test('güven, bulunmayan derleyici ve tek satır hata', {timeout: 4000}, async () => {
    const o = ortam(belge(), yol + '-olmayan153');
    o.alan.isTrusted = false;
    assert.equal(o.basla(() => assert.fail('izinsiz süreç')), undefined);
    o.alan.isTrusted = true;
    const hata = once(o.olaylar, 'hata');
    const dur = o.basla(spawn);
    await hata;
    await dur();
    assert.equal(o.hata.length, 1);
    assert.match(o.hata[0], /kemgu.serverPath/);
    assert.doesNotMatch(o.hata[0], /[\r\n]/);
});

test('komutlar kaydedilmiş dosyayı ayrı argümanla verir', async () => {
    const d = belge(), o = ortam(d);
    const dur = o.basla(sahte);
    d.isDirty = true;
    d.save = async () => false;
    await o.komut['kemgu.calistir']();
    assert.equal(o.isler.length, 0);
    d.save = async () => true;
    await o.komut['kemgu.denetle']();
    await o.komut['kemgu.calistir']();
    assert.deepEqual(o.isler.map(k => [k.yol, ...k.args]),
        [[yol, '--check', d.uri.fsPath], [yol, 'calistir', d.uri.fsPath]]);
    await dur();
});

test('kendiliğinden yayın, geç sürüm, bilinmeyen, kapalı ve silinen belge', async t => {
    const d = belge(), o = ortam(d), p = sahte();
    t.after(o.basla(() => p));
    await olay();
    const tani = [{message: 'eksik', code: 'T002', range: aralik(1, 2)}];
    p.tani(d, []);
    p.tani(d, tani);
    assert.equal(o.tarihce.at(-1)[1][0]?.code, 'T002', 'beklemeyen belgeye yayın kayboldu');
    p.tani(d, [], d.version - 1);
    assert.equal(o.tarihce.at(-1)[1][0]?.code, 'T002', 'eski sürüm güncel tanıyı sildi');
    p.tani(d, [], d.version);
    assert.deepEqual(o.tarihce.at(-1), ['tani', []]);
    const n = o.tarihce.length;
    p.tani(belge('yabancı.kem'), tani);
    assert.equal(o.tarihce.length, n);
    o.olaylar.emit('sil', {files: [d.uri]});
    assert.deepEqual(o.tarihce.at(-1), ['sil', d.uri]);
    p.tani(d, []);
    p.tani(d, tani);
    assert.equal(o.tarihce.at(-1)[0], 'sil');
    d.isClosed = true;
    o.olaylar.emit('kapat', d);
    const yeni = belge();
    o.olaylar.emit('ac', yeni);
    p.tani(yeni, tani);
    assert.equal(o.tarihce.at(-1)[1][0].code, 'T002');
    yeni.isClosed = true;
    o.olaylar.emit('kapat', yeni);
    p.tani(yeni, []);
    p.tani(yeni, tani);
    assert.deepEqual(o.tarihce.at(-1), ['sil', yeni.uri]);
});

test('kayıt yeteneğine göre yalnız kaydedilen metni gönder', async () => {
    for (const save of [false, true, {}, {includeText: false}, {includeText: true}]) {
        const d = belge(), o = ortam(d), p = sahte({openClose: true, change: 2, save});
        o.alan.textDocuments.push(belge('yan.kem'));
        const dur = o.basla(() => p);
        await olay();
        assert.equal(p.gelen[0].params.capabilities.textDocument.synchronization.didSave, true);
        const onceki = p.gelen.length;
        o.olaylar.emit('kaydet', d);
        const params = {textDocument: {uri: String(d.uri)}};
        if (save.includeText) params.text = d.getText();
        assert.deepEqual(p.gelen.slice(onceki), save ?
            [{jsonrpc: '2.0', method: 'textDocument/didSave', params}] : []);
        await dur();
    }
});

test('ara sürümü atlayan sunucuda son sürüm ve geç gelen eski yanıt', async t => {
    const d = belge(), o = ortam(d), p = sahte();
    t.after(o.basla(() => p));
    await olay();
    for (const text of ['ilk', 'son']) {
        d.version++;
        o.olaylar.emit('degis', {document: d, contentChanges: [{text}]});
    }
    p.tani(d, [], d.version);
    p.tani(d, [{message: 'eski', range: aralik(0, 1)}], d.version - 1);
    assert.deepEqual(o.tarihce.filter(([tur]) => tur === 'tani'), [['tani', []]]);
});
