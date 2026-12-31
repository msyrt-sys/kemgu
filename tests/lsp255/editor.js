'use strict';

const assert = require('node:assert/strict');
const {spawn} = require('node:child_process');
const {once} = require('node:events');
const {belge, ortam} = require('../lsp153/duzenleyici');

async function dene() {
    const d = belge();
    d.metin = 'işlev ekle(a: tam32, b: tam32) -> tam32 { ver a+b; }\n' +
        'işlev main() -> tam32 { ver ekle(2, 3); }';
    const {v, olaylar} = ortam(d, process.argv[3]);
    let imza, ara;
    v.SignatureHelp = class {};
    v.ParameterInformation = v.SignatureInformation = class {
        constructor(label) { this.label = label; }
    };
    v.languages.registerReferenceProvider = (_, f) => { ara = f; };
    v.languages.registerSignatureHelpProvider = (_, f, ...tetik) => {
        assert.deepEqual(tetik, ['(', ',']);
        imza = f;
    };
    const ilk = once(olaylar, 'tani');
    const dur = require(process.argv[2]).etkinlestir(v, {subscriptions: []}, spawn);
    try {
        assert.deepEqual(await ilk, [[]]);
        const konum = ad => ({line: 1, character: d.metin.split('\n')[1].indexOf(ad)});
        const bilgi = await imza.provideSignatureHelp(d, konum('3)'));
        assert.equal(bilgi.activeParameter, 1);
        assert.equal(bilgi.signatures[0].parameters[1].label, 'b: tam32');
        const sonuc = await ara.provideReferences(d, konum('ekle'), {includeDeclaration: false});
        assert.deepEqual(sonuc.map(x => x.range.start), [konum('ekle')]);
        console.log('VSIX imza ve başvuru OK');
    } finally {
        await dur();
    }
}

dene().catch(e => { console.error(e); process.exitCode = 1; });
