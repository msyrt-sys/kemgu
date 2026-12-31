'use strict';

const {EventEmitter} = require('node:events');
const {pathToFileURL, fileURLToPath} = require('node:url');
const path = require('node:path');

const yol = path.resolve('build/kemgu');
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
        onDidDeleteFiles: bagla('sil'), onDidOpenTextDocument: bagla('ac'), onDidCloseTextDocument: bagla('kapat'),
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
                set(u, liste) {
                    tarihce.push(['tani', liste]);
                    olaylar.emit('tani', liste);
                    olaylar.emit('yayin', u, liste);
                }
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
    return {v, alan, hata, isler, komut, tarihce, olaylar};
}

module.exports = {ortam, belge, kaynak, yol};
