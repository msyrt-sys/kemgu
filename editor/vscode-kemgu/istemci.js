'use strict';

const path = require('path');
const {homedir} = require('os');

// Başlık ve gövde ayrı okumalara, hatta bir harf birkaç parçaya bölünebilir.
function okuyucu(al) {
    let kalan = Buffer.alloc(0);
    return parca => {
        kalan = Buffer.concat([kalan, parca]);
        for (;;) {
            const son = kalan.indexOf('\r\n\r\n');
            if (son > 8192 || (son === -1 && kalan.length > 8192)) throw Error('LSP başlığı çok uzun');
            if (son === -1) return;
            const es = /^Content-Length: *(\d+)\r?$/im.exec(kalan.toString('ascii', 0, son));
            if (!es || Number(es[1]) > 16777216) throw Error('Geçersiz LSP boyu');
            const bitis = son + 4 + Number(es[1]);
            if (kalan.length < bitis) return;
            const ileti = JSON.parse(kalan.toString('utf8', son + 4, bitis));
            kalan = kalan.subarray(bitis);
            al(ileti);
        }
    };
}

function konum(p) {
    return {line: p.line, character: p.character};
}

// Derleyici metnindeki bildirim aynı belgede, 1 tabanlı UTF-8 bayt sütununda.
function bildirimEkle(v, d, tani) {
    const es = /^  Bildirim: (\d+):(\d+)$/m.exec(tani.message);
    if (!es || !v.DiagnosticRelatedInformation) return;
    const i = Number(es[1]) - 1, bayt = Number(es[2]) - 1;
    if (i < 0 || i >= d.lineCount || bayt < 0) return;
    const satir = Buffer.from(d.lineAt(i).text);
    if (bayt >= satir.length || (satir[bayt] & 0xc0) === 0x80) return;
    const k = satir.toString('utf8', 0, bayt).length;
    const yer = new v.Location(d.uri, new v.Range(i, k, i, k));
    tani.relatedInformation = [new v.DiagnosticRelatedInformation(yer, 'Beklenen tipin bildirimi')];
}

// Öneri için yalnız derleyicinin açıkça verdiği adı kullan. T009 noktayı,
// T016 ise modül adının sonrasındaki çift iki noktayı işaretler.
function duzeltme(v, d, t) {
    const {line: i, character: k} = t.range.start;
    if (i >= d.lineCount || !['T002', 'T009', 'T016', 'T017', 'T011'].includes(t.code)) return;
    const s = d.lineAt(i).text;
    let a = k;
    if (t.code === 'T009' && s[k] === '.') a += 1 + /^\s*/.exec(s.slice(k+1))[0].length;
    if (t.code === 'T016' && s.startsWith('::', k)) {
        const sol = /[\p{L}_0-9]+\s*$/u.exec(s.slice(0, k));
        if (!sol) return;
        a = sol.index;
    }
    const ad = /^[\p{L}_][\p{L}_0-9]*/u.exec(s.slice(a))?.[0];
    if (!ad || /[\p{L}_0-9]$/u.test(s.slice(0, a))) return;
    const oner = /`([\p{L}_][\p{L}_0-9]*)` (?:mi demek istediniz\?|(?:alanını|modülünü|tipini) deneyin\.)$/u.exec(t.message);
    const b = a + ad.length;
    let baslik, son, metin;
    if (oner && oner[1] !== ad) {
        baslik = ad + ' yerine ' + oner[1] + ' kullan';
        son = b;
        metin = oner[1];
    } else {
        // Yalnız yalın atamanın başında bildirim ekle. Karşılaştırma,
        // bileşik atama ve kendine bağlı ilk değer uygun değil.
        const sag = /^\s*=(?!=|>)\s*([^;]+);/.exec(s.slice(b));
        if (t.code !== 'T002' || !t.message.startsWith(ad + ' bu kapsamda tanımlı değil.')
            || !/(?:^|[;{}])\s*$/.test(s.slice(0, a)) || !sag
            || sag[1].split(/[^\p{L}_0-9]+/u).includes(ad)) return;
        baslik = ad + ' değişkenini bildir';
        son = a;
        metin = 'değişken ';
    }
    const is = new v.CodeAction(baslik, v.CodeActionKind.QuickFix);
    is.diagnostics = [t];
    is.edit = new v.WorkspaceEdit();
    is.edit.replace(d.uri, new v.Range(i, a, i, son), metin);
    return is;
}

// Sözcük tamamlamasını ve düzenlenebilir alanlarını aynı öğede sun.
const parcalar = new Map(Object.entries({
    'boş': '', 'bölge': '', 'delege': '($1, $2)', 'değer': '($1)',
    'değil': ' $1', 'değilse': ' {\n\t$0\n}', 'değişken': ' $1: $2 = $3;',
    'doğru': '', 'dışa': ' işlev $1() -> $2 {\n\t$0\n}', 'eğer': ' $1 {\n\t$0\n}',
    'eşleş': ' $1 {\n\t$2 => { $0 }\n}', 'genel': ' işlev $1() -> $2 {\n\t$0\n}',
    'geri_al': '($1);', 'gerçekzamanlı': ' işlev $1() -> $2 {\n\t$0\n}',
    'görev': '<$1>', 'güvensiz': ' {\n\t$0\n}', 'hata': '($1)', 'hiç': '',
    'iken': ' $1 {\n\t$0\n}', 'imha': '($1);', 'için': ' $1: $2 {\n\t$0\n}',
    'işlev': ' $1($2) -> $3 {\n\t$0\n}', 'kanal': '<$1>', 'kendin': '',
    'kullan': ' $1;', 'küresel': ' değişken $1: $2 = $3;', 'modül': ' $1 {\n\t$0\n}',
    'olarak': ' $1', 'sabit': ' $1: $2 = $3;', 'sabitsüre': '<$1>',
    'satıriçi_asm': ' { mimari: $1 şablon: "$2" }', 'seçimlik': '<$1>',
    'sonuç': '<$1, $2>', 'tamam': '($1)', 'tekkez': '<$1>', 'uygula': ' $1 için $2 {\n\t$0\n}',
    've': ' $1', 'vektör': '<$1, $2>', 'ver': ' $1;', 'veya': ' $1', 'yanlış': '',
    'yapı': ' $1 {\n\t$2: $3;\n}', 'yetki': '<$1>', 'çeşit': ' $1 {\n\t$0\n}',
    'çıplak': ' işlev $1() -> $2 {\n\t$0\n}', 'özellik': ' $1 {\n\t$0\n}'
}));

function tamamlamalar(v, liste) {
    const sonuc = [];
    for (const [ad, ek] of parcalar) {
        const oge = new v.CompletionItem(ad, v.CompletionItemKind.Snippet);
        oge.insertText = new v.SnippetString(ad + (ek || '$0'));
        sonuc.push(oge);
    }
    for (const {label, kind, detail} of liste.items) {
        if (parcalar.has(label)) continue;
        const oge = new v.CompletionItem(label, kind - 1);
        oge.detail = detail;
        sonuc.push(oge);
    }
    return sonuc;
}

function etkinlestir(v, baglam, spawn) {
    const alan = v.workspace;
    if (!alan.isTrusted) return;
    const yol = alan.getConfiguration('kemgu').get('serverPath') ||
        path.join(homedir(), '.local', 'kemgu', 'kemgu');
    const hata = ileti => v.window.showErrorMessage(ileti.replace(/[\r\n]+/g, ' '));
    if (!path.isAbsolute(yol)) {
        hata('KEMGU için kemgu.serverPath ayarına mutlak bir dosya yolu yazın.');
        return;
    }

    const tanilar = v.languages.createDiagnosticCollection('kemgu');
    const ekle = (...kayitlar) => baglam.subscriptions.push(...kayitlar);
    const dil = {language: 'kemgu', scheme: 'file'};
    const uygun = d => d?.languageId === dil.language && d.uri.scheme === dil.scheme;
    const aralik = ({start: a, end: b}) => new v.Range(a.line, a.character, b.line, b.character);
    const silinen = new WeakSet();
    let oturum, kapali = false, tekrar = 0;

    function baslat() {
        const p = spawn(yol, ['--lsp'], {stdio: ['pipe', 'pipe', 'ignore']});
        const bekleyen = new Map();
        const acik = new Map();
        const kuyruk = new Set();
        let donem = 0;
        let no = 0, bitti = false, yetenek;
        let tamam;
        const son = new Promise(coz => { tamam = coz; });

        function gonder(method, params, id) {
            if (bitti) return;
            const govde = JSON.stringify({jsonrpc: '2.0', method, params, id});
            p.stdin.write('Content-Length: ' + Buffer.byteLength(govde) + '\r\n\r\n' + govde);
        }

        function iste(method, params, sure = 5000) {
            if (bitti) return Promise.reject(Error('KEMGU durdu'));
            return new Promise((coz, reddet) => {
                const id = ++no;
                const saat = setTimeout(() => {
                    bekleyen.delete(id);
                    reddet(Error('KEMGU zaman aşımı: ' + method));
                }, sure);
                bekleyen.set(id, {coz, reddet, saat});
                gonder(method, params, id);
            });
        }

        function bitir(neden) {
            if (bitti) return;
            bitti = true;
            yetenek = undefined;
            if (!kapali) tanilar.clear();
            for (const is of bekleyen.values()) {
                clearTimeout(is.saat);
                is.reddet(Error('KEMGU durdu'));
            }
            bekleyen.clear();
            if (p.exitCode === null && !p.signalCode && p.pid) p.kill('SIGKILL');
            tamam();
            if (kapali) return;
            if (['ENOENT', 'EACCES'].includes(neden.code)) {
                hata('KEMGU başlatılamadı. kemgu.serverPath ayarını ve çalıştırma iznini denetleyin: ' + yol);
            } else if (tekrar++ < 2) {
                baslat();
            } else {
                hata('KEMGU dil sunucusu iki yeniden başlatmadan sonra durdu. ' + neden.message);
            }
        }

        // Sunucu önceki tuşu incelerken aynı belgenin artımlı düzenlemelerini
        // sırayla biriktir. Başka bir belge, kayıt veya sorgu araya giremez.
        let toplu;
        function bosalt() {
            if (!toplu) return;
            const {d, fark, surum} = toplu;
            toplu = undefined;
            bildir(d, 'didChange', fark, surum);
        }

        // Açık belge kimliğini sakla. Sürümsüz yanıtlar aynı URI kapatılıp
        // yeniden açılsa da gönderildikleri sıradaki belgeye aittir.
        function bildir(d, tur, degisimler, gecikenSurum) {
            if (!uygun(d) || !yetenek || kapali || silinen.has(d)) return;
            const uri = d.uri.toString();
            if (tur !== 'didOpen' && acik.get(uri)?.d !== d) return;
            donem++;
            const onceki = acik.get(uri);
            if (gecikenSurum == null && tur === 'didChange' && degisimler[0].range &&
                onceki.tur === tur && kuyruk.has(onceki) && (!toplu || toplu.d === d)) {
                toplu ??= {d, fark: []};
                toplu.surum = d.version;
                const son = toplu.fark.at(-1);
                const {start, end} = degisimler[0].range;
                // Aynı satırdaki bitişik eklemelerde UTF-16 uzunluğu LSP sütunudur.
                if (son && !/[\r\n]/.test(son.text) && start.line === end.line &&
                    start.character === end.character && son.range.start.line === start.line &&
                    son.range.start.character + son.text.length === start.character) {
                    son.text += degisimler[0].text;
                } else toplu.fark.push(...degisimler);
                if (toplu.fark.length >= 32) bosalt();
                return;
            }
            bosalt();
            const kayit = yetenek.textDocumentSync?.save;
            if (tur === 'didSave' && !kayit) return;

            const bildirim = {uri, d, tur, surum: gecikenSurum ?? d.version};
            if (tur === 'didClose') acik.delete(uri);
            else acik.set(uri, bildirim);
            kuyruk.add(bildirim);

            const textDocument = {uri};
            if (tur === 'didSave') {
                gonder('textDocument/didSave', {textDocument, text: kayit.includeText ? d.getText() : undefined});
                return;
            }
            if (tur !== 'didClose') textDocument.version = bildirim.surum;
            if (tur === 'didOpen') Object.assign(textDocument, {languageId: 'kemgu', text: d.getText()});
            tanilar.delete(d.uri);
            gonder('textDocument/' + tur, {textDocument, contentChanges: degisimler});
        }

        const oku = okuyucu(m => {
            if (bitti) return;
            if (m.method === 'textDocument/publishDiagnostics') {
                const {uri, diagnostics, version} = m.params;
                const belge = acik.get(uri);
                // KEMGU önce tüketicileri, ardından değişen belgenin kendisini
                // yayımlar. Araya giren tüketici yayını, o belge için daha sonra
                // gönderdiğimiz düzenlemenin yanıtı sayılmamalı.
                if (version != null && version === belge?.surum) {
                    // Sürümlü sunucu ara sürümleri atlayabilir.
                    for (const is of kuyruk) if (is.uri === uri) kuyruk.delete(is);
                } else {
                    const ilk = kuyruk.values().next().value;
                    if (ilk?.uri === uri) kuyruk.delete(ilk);
                }
                if (toplu && toplu.d === belge?.d && !kuyruk.has(belge)) {
                    bosalt();
                    return;
                }
                if (!belge || kapali || kuyruk.has(belge)) return;
                const {d, surum} = belge;
                if (d.isClosed || d.version !== surum || (version != null && version !== surum)) return;
                belge.tanilar = diagnostics;
                tanilar.set(d.uri, diagnostics.map(t => {
                    const tani = new v.Diagnostic(aralik(t.range), t.message, (t.severity || 1) - 1);
                    tani.code = t.code;
                    tani.source = t.source || 'kemgu';
                    bildirimEkle(v, d, tani);
                    return tani;
                }));
                return;
            }
            const is = bekleyen.get(m.id);
            if (!is) return;
            clearTimeout(is.saat);
            bekleyen.delete(m.id);
            if (m.error) is.reddet(Error(m.error.message));
            else is.coz(m.result);
        });

        p.on('error', bitir);
        p.stdin.on('error', bitir);
        p.stdout.on('error', bitir);
        p.stdout.on('data', b => {
            try { oku(b); } catch (e) { bitir(e); }
        });
        p.on('close', kod => bitir(Error('Çıkış kodu ' + kod)));

        async function durdur() {
            if (!bitti) {
                try {
                    await iste('shutdown', null, 750);
                    gonder('exit');
                    p.stdin.end();
                } catch (e) { bitir(e); }
                const saat = setTimeout(() => bitir(Error('Kapanış zaman aşımı')), 750);
                await son;
                clearTimeout(saat);
            }
        }

        // Seçmeli içe aktarımlardaki yalın çağrıları kurulu sunucunun
        // nitelikli başvurularına ekle. Yorum ve dizgilerde ad arama.
        async function secmeler(kayit, ad) {
            const {uri, d} = kayit;
            if (d.version !== kayit.surum) return [];
            if (!kayit.secimler) {
                const satirlar = d.getText().split(/\r?\n/);
                kayit.secimler = [];
                const desen = /(?:^|[;}\s])kullan\s+([\p{L}_][\p{L}_0-9]*)\s*::\s*\{([^{};]+)\}\s*;/gu;
                for (const [i, s] of satirlar.entries()) {
                    for (const m of s.matchAll(desen)) {
                        const bas = m.index + m[0].indexOf('{') + 1;
                        kayit.secimler.push({i, bas, son: bas + m[2].length, modul: m[1]});
                    }
                }
            }
            if (!kayit.secimler.some(x => d.lineAt(x.i).text.slice(x.bas, x.son)
                .split(',').some(a => a.trim() === ad))) return [];
            const tipler = yetenek.semanticTokensProvider.legend.tokenTypes;
            kayit.belirtecler ??= iste('textDocument/semanticTokens/full', {textDocument: {uri}});
            const {data} = await kayit.belirtecler;
            if (acik.get(uri) !== kayit || kayit.surum !== d.version) return [];
            const adlar = [];
            let golgeOlabilir = false;
            let line = 0, character = 0;
            for (let j = 0; j < data.length; j += 5) {
                line += data[j];
                character = (data[j] ? 0 : character) + data[j+1];
                if (tipler[data[j+3]] !== 'variable' || data[j+2] !== ad.length) continue;
                const s = d.lineAt(line).text;
                const bitis = character + ad.length;
                if (s.slice(character, bitis) !== ad) continue;
                const secim = kayit.secimler.find(x => x.i === line && x.bas <= character && bitis <= x.son);
                if (!secim) {
                    // Tüm geçişler çağrıysa aynı adla yerel bildirim olamaz.
                    // Bir bağ adayı varsa gölgeyi tek tek sunucuya çözdür.
                    const on = s.slice(0, character), son = s.slice(bitis);
                    if (!/^\s*\(/.test(son) || /işlev\s+$/.test(on)) golgeOlabilir = true;
                    if (/(?:\.|::)\s*$/.test(on) || /^\s*:(?!:)/.test(son)) continue;
                }
                const range = {start: {line, character}, end: {line, character: bitis}};
                adlar.push({uri, range, modul: secim?.modul});
            }
            const kaynak = adlar.filter(x => x.modul);
            if (kaynak.length !== 1) return [];
            const yol = path.join(path.dirname(d.uri.fsPath), kaynak[0].modul + '.kem');
            const yan = [...acik.values()].find(x => x.d.uri.fsPath === yol);
            if (!yan) return [];
            return [{yan, adlar, golgeOlabilir}];
        }

        async function gezin(kayit, p, tur, ek, normal) {
            const {uri, d} = kayit;
            const s = d.lineAt(p.line).text;
            const ad = [...s.matchAll(/[\p{L}_][\p{L}_0-9]*/gu)].find(m =>
                m.index <= p.character && p.character <= m.index + m[0].length)?.[0];
            if (!ad) return normal();
            const sor = (tur, uri, position, ek) =>
                iste('textDocument/' + tur, {textDocument: {uri}, position, ...ek});
            const baglar = [];
            for (const x of tur === 'definition' ? [kayit] : acik.values()) {
                baglar.push(...await secmeler(x, ad));
            }
            if (!baglar.length) return normal();
            const bag = baglar.find(b => b.adlar.some(x => x.uri === uri &&
                x.range.start.line === p.line && x.range.start.character <= p.character &&
                p.character <= x.range.end.character));
            let hedef;
            if (!bag || bag.golgeOlabilir) {
                hedef = await sor('definition', uri, konum(p));
                if (hedef && tur === 'definition') return hedef;
            }
            if (!hedef) {
                if (!bag) return normal();
                bag.yan.simgeler ??= iste('textDocument/documentSymbol', {textDocument: {uri: bag.yan.uri}});
                const simgeler = await bag.yan.simgeler;
                const aday = simgeler.filter(x => x.name === ad && x.kind === 12);
                if (aday.length !== 1) return normal();
                hedef = {uri: bag.yan.uri, range: aday[0].selectionRange};
            }
            const ilgili = baglar.filter(x => x.yan.uri === hedef.uri);
            if (!ilgili.length) return normal();
            if (ilgili[0].yan.d.version !== ilgili[0].yan.surum) return;
            const yer = hedef.range.start;
            const satir = ilgili[0].yan.d.lineAt(yer.line).text;
            if (!/(?:^|\s)genel\s+işlev\s+$/.test(satir.slice(0, yer.character))) return normal();
            if (tur === 'definition') return hedef;
            if (tur === 'rename') {
                for (const {adlar} of ilgili) {
                    const belge = acik.get(adlar[0].uri);
                    if (!belge) return;
                    const adlarMetni = belge.d.getText().split(/[^\p{L}_0-9]+/u);
                    if (adlarMetni.includes(ek.newName)) throw Error('Yeni ad tüketici belgede kullanılıyor');
                }
            }
            const sonuc = await sor(tur, hedef.uri, yer, ek);
            const anahtar = x => x.range.start.line + ',' + x.range.start.character;
            for (const {adlar, golgeOlabilir} of ilgili) {
                const u = adlar[0].uri;
                const mevcut = tur === 'references' ? sonuc.filter(x => x.uri === u) : sonuc.changes[u] || [];
                const bilinen = new Set(mevcut.map(anahtar));
                for (const x of adlar) {
                    if (bilinen.has(anahtar(x))) continue;
                    // Yerel bağ ve başka modülün aynı adlı işlevi korunur.
                    if (golgeOlabilir && !x.modul && await sor('definition', x.uri, x.range.start)) continue;
                    if (tur === 'references') {
                        sonuc.push({uri: x.uri, range: x.range});
                    } else {
                        const liste = sonuc.changes[x.uri] ??= [];
                        liste.push({range: x.range, newText: ek.newName});
                    }
                }
            }
            return sonuc;
        }

        async function sor(d, position, tur, ek, iptal) {
            if (!yetenek?.[tur + 'Provider'] || iptal?.isCancellationRequested) return;
            const surum = d.version;
            bosalt();
            const uri = d.uri.toString();
            const kayit = acik.get(uri);
            if (kayit?.d !== d) return;
            const gezinti = ['definition', 'references', 'rename'].includes(tur);
            const baslangic = donem;
            const gonderSor = () => iste('textDocument/' + tur, {
                textDocument: {uri}, position: konum(position), ...ek
            });
            // Son tamamlama aynı belge sürümünde ve konumda paylaşılır.
            let sonuc;
            if (tur === 'completion') {
                const yer = position.line + ',' + position.character;
                if (kayit.yer !== yer) {
                    kayit.yer = yer;
                    kayit.cevap = gonderSor().catch(e => {
                        if (kayit.yer === yer) kayit.yer = undefined;
                        throw e;
                    });
                }
                sonuc = await kayit.cevap;
                if (sonuc?.isIncomplete) kayit.yer = undefined;
            } else if (gezinti && acik.size > 1 && yetenek.signatureHelpProvider &&
                       yetenek.semanticTokensProvider?.full && yetenek.documentSymbolProvider) {
                sonuc = await gezin(kayit, position, tur, ek, gonderSor);
            } else sonuc = await gonderSor();
            if (gezinti && baslangic !== donem) return;
            if (!bitti && !kapali && !d.isClosed && d.version === surum &&
                !iptal?.isCancellationRequested) return sonuc;
        }

        function duzelt(d, liste) {
            const kayit = acik.get(d.uri.toString());
            if (bitti || kapali || d.isClosed || kayit?.d !== d || kayit.surum !== d.version) return [];
            return liste.filter(t => t.source === 'kemgu' && kayit.tanilar?.some(x =>
                x.code === t.code && x.message === t.message &&
                x.range.start.line === t.range.start.line && x.range.start.character === t.range.start.character
            )).map(t => duzeltme(v, d, t)).filter(Boolean);
        }

        oturum = {bildir, sor, durdur, duzelt};
        iste('initialize', {processId: process.pid, rootUri: null,
            capabilities: {textDocument: {synchronization: {didSave: true}}}})
            .then(sonuc => {
                if (kapali || bitti) return;
                yetenek = sonuc.capabilities;
                gonder('initialized', {});
                const etkin = v.window.activeTextEditor?.document;
                if (alan.textDocuments.includes(etkin)) bildir(etkin, 'didOpen');
                for (const d of alan.textDocuments) if (d !== etkin) bildir(d, 'didOpen');
            }).catch(bitir);
    }

    async function komut(kip) {
        const d = v.window.activeTextEditor?.document;
        if (!uygun(d)) return hata('Önce bir .kem dosyası açın.');
        if (d.isDirty && !await d.save()) return;
        const is = new v.ProcessExecution(yol, [kip, d.uri.fsPath]);
        const gorev = new v.Task({type: 'kemgu', kip}, v.TaskScope.Workspace, kip, 'KEMGU', is);
        return v.tasks.executeTask(gorev);
    }

    ekle(tanilar,
        alan.onDidOpenTextDocument(d => oturum.bildir(d, 'didOpen')),
        alan.onDidCloseTextDocument(d => oturum.bildir(d, 'didClose')),
        alan.onDidChangeTextDocument(({document: d, contentChanges: fark}) => {
            if (!uygun(d) || !fark.length) return;
            // Tek düzenlemenin aralığı eski belgeye göre UTF-16'dır. Çoklu
            // imleçte çakışan eski aralıklar yerine son metni bir kez gönder.
            const {range, text} = fark[0];
            const degisim = fark.length === 1 && range
                ? {range: {start: konum(range.start), end: konum(range.end)}, text}
                : {text: d.getText()};
            oturum.bildir(d, 'didChange', [degisim]);
        }),
        alan.onDidSaveTextDocument(d => {
            if (silinen.delete(d)) oturum.bildir(d, 'didOpen');
            oturum.bildir(d, 'didSave');
        }),
        v.languages.registerDefinitionProvider(dil, {
            async provideDefinition(d, p, iptal) {
                const yer = await oturum.sor(d, p, 'definition', {}, iptal);
                if (yer) return new v.Location(v.Uri.parse(yer.uri), aralik(yer.range));
            }
        }),
        v.languages.registerRenameProvider(dil, {
            async provideRenameEdits(d, p, newName, iptal) {
                const sonuc = await oturum.sor(d, p, 'rename', {newName}, iptal);
                if (!sonuc) return;
                const yama = new v.WorkspaceEdit();
                for (const [uri, liste] of Object.entries(sonuc.changes))
                    for (const e of liste) yama.replace(v.Uri.parse(uri), aralik(e.range), e.newText);
                return yama;
            }
        }),
        v.commands.registerCommand('kemgu.denetle', () => komut('--check')),
        v.commands.registerCommand('kemgu.calistir', () => komut('calistir')));
    if (alan.onDidDeleteFiles) ekle(alan.onDidDeleteFiles(({files}) => {
        const yollar = new Set(files.map(u => u.toString()));
        for (const d of alan.textDocuments) {
            if (uygun(d) && yollar.has(d.uri.toString())) {
                oturum.bildir(d, 'didClose');
                silinen.add(d);
            }
        }
    }));
    if (v.languages.registerCodeActionsProvider) ekle(v.languages.registerCodeActionsProvider(dil, {
        provideCodeActions(d, aralik, baglam, iptal) {
            return iptal?.isCancellationRequested ? [] : oturum.duzelt(d, baglam.diagnostics);
        }
    }, {providedCodeActionKinds: [v.CodeActionKind.QuickFix]}));
    if (v.languages.registerCompletionItemProvider) ekle(v.languages.registerCompletionItemProvider(dil, {
        async provideCompletionItems(d, p, iptal) {
            const liste = await oturum.sor(d, p, 'completion', {}, iptal);
            if (!liste) return;
            return tamamlamalar(v, liste);
        }
    }, '.'));
    baslat();
    let kapanis;
    function durdur() {
        kapali = true;
        return kapanis ??= oturum.durdur();
    }
    ekle({dispose: durdur});
    return durdur;
}

module.exports = {etkinlestir, okuyucu, tamamlamalar};
