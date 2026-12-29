'use strict';

const {test} = require('node:test');
const assert = require('node:assert/strict');
const {spawn} = require('node:child_process');
const {EventEmitter, once} = require('node:events');
const {pathToFileURL, fileURLToPath} = require('node:url');
const path = require('node:path');
const {etkinlestir, okuyucu} = require('../../editor/vscode-kemgu/istemci');

const yol = path.resolve('build/kemgu');
const olay = () => new Promise(coz => setImmediate(coz));
const konum = character => ({line: 0, character});
const aralik = (a, b) => ({start: konum(a), end: konum(b)});
const uri = s => ({scheme: 'file', toString: () => s, fsPath: fileURLToPath(s)});
const kaynak = 'sabit S: metin = "😀"; işlev main() -> tam32 { ver şey; }';

function belge(ad = 'örnek boş.kem') {
    return {uri: uri(pathToFileURL(path.resolve('build', ad)).href), languageId: 'kemgu',
        version: 1, metin: kaynak, getText() { return this.metin; }};
}

// Yalnız uzantının kullandığı düzenleyici yüzeyi. Tanı gelişini olayla bekle.
function ortam(d, program = yol) {
    const olaylar = new EventEmitter();
    const hata = [], isler = [], tarihce = [], komut = {};
    const kayit = () => ({dispose() {}});
    const bagla = ad => f => { olaylar.on(ad, f); return kayit(); };
    const alan = {
        isTrusted: true, getConfiguration: () => ({get: () => program}), textDocuments: [d],
        onDidOpenTextDocument: bagla('ac'), onDidCloseTextDocument: bagla('kapat'),
        onDidChangeTextDocument: bagla('degis'), onDidSaveTextDocument: bagla('kaydet')
    };
    const v = {
        workspace: alan, Uri: {parse: uri},
        window: {activeTextEditor: {document: d}, showErrorMessage: s => {
            hata.push(s);
            olaylar.emit('hata', s);
        }},
        Range: class { constructor(l, a, m, b) {
            this.start = {line: l, character: a}; this.end = {line: m, character: b};
        }},
        Diagnostic: class { constructor(range, message, severity) { Object.assign(this, {range, message, severity}); }},
        Location: class { constructor(uri, range) { Object.assign(this, {uri, range}); }},
        WorkspaceEdit: class {
            edits = [];
            replace(uri, range, text) { this.edits.push({uri, range, text}); }
        },
        languages: {
            createDiagnosticCollection: () => ({
                ...kayit(), delete(u) { tarihce.push(['sil', u]); }, clear() { tarihce.push(['temizle']); },
                set(u, liste) { tarihce.push(['tani', liste]); olaylar.emit('tani', liste); }
            }),
            registerDefinitionProvider(_, f) { v.tanim = f; return kayit(); },
            registerRenameProvider(_, f) { v.ad = f; return kayit(); }
        },
        commands: {registerCommand(ad, f) { komut[ad] = f; return kayit(); }},
        TaskScope: {Workspace: 2},
        ProcessExecution: class { constructor(yol, args) { Object.assign(this, {yol, args}); }},
        Task: class { constructor(t, kapsam, ad, kaynak, is) { this.is = is; }},
        tasks: {executeTask(t) { isler.push(t.is); }}
    };
    return {v, alan, hata, isler, komut, tarihce, olaylar,
        basla: calistir => etkinlestir(v, {subscriptions: []}, calistir)};
}

function paket(m) {
    const b = Buffer.from(JSON.stringify(m));
    return Buffer.concat([Buffer.from('Content-Length: ' + b.length + '\r\n\r\n'), b]);
}

function sahte() {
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
        if (m.method === 'initialize') p.yaz({id: m.id, result: {capabilities: {definitionProvider: true}}});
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
    o.alan.textDocuments = [yeni, belge('yan.kem')];
    const onceki = p.gelen.length;
    o.olaylar.emit('kaydet', o.alan.textDocuments[1]);
    const yenileme = p.gelen.slice(onceki);
    assert.deepEqual(yenileme.map(m => m.method), ['textDocument/didClose', 'textDocument/didOpen']);
    for (const m of yenileme) assert.equal(m.params.textDocument.uri, yeni.uri.toString());
    p.tani(yeni, []);
    assert.equal(o.tarihce.at(-1)[0], 'sil');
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
    const o = ortam(belge(), path.resolve('build/olmayan153/kemgu'));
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
