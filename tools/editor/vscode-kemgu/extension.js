'use strict';

const vscode = require('vscode');
const {spawn} = require('child_process');
const {isAbsolute} = require('path');

// Content-Length UTF-8 bayt sayısıdır. Bir okuma birden çok ileti ya da
// tek bir Türkçe harfin ilk baytını içerebilir.
function okuyucu(al) {
    let kalan = Buffer.alloc(0);
    return parca => {
        kalan = Buffer.concat([kalan, parca]);
        for (;;) {
            const son = kalan.indexOf('\r\n\r\n');
            if (son < 0) return;
            const baslik = kalan.toString('ascii', 0, son);
            const es = /^Content-Length:\s*(\d+)\s*$/im.exec(baslik);
            if (!es) throw new Error('Content-Length eksik');
            const sinir = son + 4 + Number(es[1]);
            if (kalan.length < sinir) return;
            const ileti = JSON.parse(kalan.toString('utf8', son + 4, sinir));
            kalan = kalan.subarray(sinir);
            al(ileti);
        }
    };
}

exports.activate = function (baglam) {
    const alan = vscode.workspace;
    const yol = alan.getConfiguration('kemgu').get('serverPath');
    if (!alan.isTrusted || !yol) return;
    if (!isAbsolute(yol)) {
        vscode.window.showErrorMessage('kemgu.serverPath mutlak bir yol olmalı.');
        return;
    }

    const surec = spawn(yol, ['--lsp'], {stdio: ['pipe', 'pipe', 'ignore']});
    const tanilar = vscode.languages.createDiagnosticCollection('kemgu');
    const kayitlar = [];
    let kapali = false;
    function gonder(method, params, id) {
        if (!surec.stdin.writable) return;
        const govde = JSON.stringify({jsonrpc: '2.0', method, params, id});
        surec.stdin.write('Content-Length: ' + Buffer.byteLength(govde) + '\r\n\r\n' + govde);
    }
    function bitir(hata) {
        if (kapali) return;
        kapali = true;
        for (const k of kayitlar) k.dispose();
        tanilar.dispose();
        if (hata) {
            vscode.window.showErrorMessage('KEMGU LSP: ' + hata.message);
            surec.kill();
        } else {
            gonder('shutdown', null, 2);
            gonder('exit');
            surec.stdin.end();
        }
    }
    function ac(d) {
        if (d.languageId !== 'kemgu') return;
        gonder('textDocument/didOpen', {textDocument: {
            uri: d.uri.toString(), languageId: 'kemgu', version: d.version, text: d.getText()
        }});
    }
    function baslat() {
        gonder('initialized', {});
        alan.textDocuments.forEach(ac);
        kayitlar.push(alan.onDidOpenTextDocument(ac));
        kayitlar.push(alan.onDidChangeTextDocument(({document: d, contentChanges}) => {
            if (d.languageId !== 'kemgu' || !contentChanges.length) return;
            gonder('textDocument/didChange', {
                textDocument: {uri: d.uri.toString(), version: d.version},
                contentChanges: [{text: d.getText()}]
            });
        }));
        kayitlar.push(alan.onDidCloseTextDocument(d => {
            if (d.languageId !== 'kemgu') return;
            tanilar.delete(d.uri);
            gonder('textDocument/didClose', {textDocument: {uri: d.uri.toString()}});
        }));
    }
    const oku = okuyucu(m => {
        if (kapali) return;
        if (m.error) throw new Error(m.error.message);
        if (m.id === 1 && m.result) baslat();
        if (m.method !== 'textDocument/publishDiagnostics') return;
        const {uri, diagnostics} = m.params;
        tanilar.set(vscode.Uri.parse(uri), diagnostics.map(t => {
            const {start: a, end: b} = t.range;
            const aralik = new vscode.Range(a.line, a.character, b.line, b.character);
            const tani = new vscode.Diagnostic(aralik, t.message, (t.severity || 1) - 1);
            tani.code = t.code;
            tani.source = 'kemgu';
            return tani;
        }));
    });
    baglam.subscriptions.push({dispose: () => bitir()});
    surec.on('error', bitir);
    surec.stdin.on('error', bitir);
    surec.on('close', kod => bitir(new Error('Sunucu kapandı (' + kod + ')')));
    surec.stdout.on('data', veri => {
        try { oku(veri); } catch (hata) { bitir(hata); }
    });
    gonder('initialize', {processId: process.pid, rootUri: null, capabilities: {}}, 1);
};
