"""Üretecin kendi kaynağını ve bir işlevini gerçek konukta derlemeyi dene."""
from pathlib import Path
import re
import shutil
import subprocess
import sys

from acilis_kaydi import icerik
from boru_kahin import BoruConsole
from dalga12_fat import Fat
from dalga12_kahin import boot, wait_for
from dalga55_ir import llvm, simge_siniri
from dalga57_olcum import clang_olc, konuk_olc
from dalga55_korpus import konak
from surec_elf import derle
from surec_imaj import imajlar

sys.path.insert(0, 'tools/codex')
from dalga56_oz import PARCA, kaynak, olc


class UreticiKonsolu(BoruConsole):
    kaynak = None
    oran = 1.0

    def komut_bekle(self, dene):
        if not self.kaynak:
            return super().komut_bekle(dene)
        # --llvm bitmeden boru çıktısı veya yeni tahsis olmayabilir.
        # Dalga 108'de ilk girdi 218,58 vCPU sn sürdü. Eski 88,5 sn
        # kalibrasyonun kendisini kesiyordu. 59 KiB için 354 vCPU sn.
        # Sonraki girdide aynı konukta ölçülen hız geçerli. Katsayı ve
        # bekle() içindeki duvar tavanı da sınırlı (bütçenin dört katı).
        kib = (self.kaynak.stat().st_size + 1023) // 1024
        oran = 4.0 if self.kaynak == PARCA else self.oran
        butce = kib * 1.5 * oran
        bas = self.komut_saati()
        try:
            return wait_for(self.p, dene, seconds=butce, ilerleme=lambda _: self.ser.stat().st_size,
                            saat=self.komut_saati, aralik=.05)
        finally:
            sure = self.komut_saati() - bas
            print('ÖZ', self.kaynak.name, round(sure, 2), 'vCPU sn, oran', round(oran, 3),
                  'ölçekli', round(sure / oran, 2), flush=True)
            if self.kaynak == PARCA:
                self.oran = min(10.0, max(1.0, sure / 32.71))
            # Console.run'ın istemi ikinci kez okuması kalibrasyonu silmez.
            self.kaynak = None


def kos(w, d):
    paket = {}
    for ad, p in [('kemgu', Path('test/kullanici/kemgu.kem')), ('olc', PARCA.with_name('ir_olc.kem')),
                  ('ir', PARCA)]:
        hedef = w / (ad + '.elf')
        derle(d, p, hedef)
        paket[hedef.name] = hedef.read_bytes()
    birim = kaynak(w, d)
    tam = llvm(birim)
    clang_olc(w, d, 'x86_64', tam)
    # Ölçüm için yalnız ret dönüşüne iki sayaç ekle. Girdi asıl aracın IR'ı.
    for ad in ('ir_elf.kem', 'ir_arm64.kem', 'ir_x86_64.kem'):
        shutil.copyfile(PARCA.with_name(ad), w / ad)
    giris = w / 'ir_x86_64.kem'
    kod = giris.read_text(encoding='utf-8')
    red = 'eğer n<=0 { ver 1; }'
    assert kod.count(red) == 1
    giris.write_text(kod.replace(red, '''eğer n<=0 {
        değişken son_tik: tam64=sis_tik();
        değişken tepe: tam64=ir_heap();
        kag_satir(tam_metin(ilk)); kag_satir(tam_metin(son_tik)); kag_satir(tam_metin(tepe)); ver 1;
    }'''), encoding='utf-8')
    derle(d, w / 'ir_elf.kem', w / 'say.elf')
    paket['say.elf'] = (w / 'say.elf').read_bytes()
    # Konuk ön ucunda tam yorumlu kaynak yığın sınırına geliyor (C56-003).
    # Yorumlar çıkarılınca IR aynı kalmalı.
    on_kaynak = birim
    sade = w / 'sade.kem'
    sade.write_bytes(b''.join(s.lstrip(b' \t') for s in on_kaynak.read_bytes().splitlines(keepends=True)
                              if not s.lstrip().startswith(b'//')))
    derleyici = 'build/codegen'
    komut = [derleyici, '--llvm', '--mimari', 'x86_64-none']
    assert subprocess.check_output([*komut, sade]) == subprocess.check_output([*komut, on_kaynak])
    satir, = [s for s in PARCA.read_text(encoding='utf-8').splitlines() if s.startswith('işlev ir_hizala(')]
    alt = w / 'alt.kem'
    alt.write_text(satir + '\nişlev main() -> tam32 { ver ir_hizala(39, 6) olarak tam32; }\n', encoding='utf-8')
    assert konak(w, alt) == (42, b'')
    tek = subprocess.run(['build/codegen', '--llvm', '--mimari', 'x86_64-none', PARCA], capture_output=True)
    assert tek.returncode == 1 and tek.stderr.startswith(b'T002 ') and not tek.stdout
    assert len(tam) > 65536
    print('ÖZ IR', d, len(tam), olc(tam), flush=True)
    engel = b'@kem_bump = internal global i64 0'
    assert tam.index(b'%IrOkur = type {') < tam.index(engel)
    sinir = llvm(alt).ljust(65536, b'\n')
    dosyalar = {'alt.kem': alt.read_bytes(), 'tek.kem': PARCA.read_bytes(),
                'tam.kem': sade.read_bytes(), 'konak.ll': tam, 'tam.ll': sinir,
                'uzun.ll': sinir.ljust(131073, b'\n'),
                'bozuk.ll': sinir + b'beklenmeyen\n',
                'fazla.ll': sinir.ljust(2097153, b'\n'),
                'kesirli.kem': Path('runtime/kem_kesirli.kem').read_bytes(),
                'bayt.kem': Path('drivers/ag/bayt.kem').read_bytes()}
    dosyalar['simge.ll'], dosyalar['cok.ll'], simge_tani = simge_siniri(b'x86_64')
    usb, nvme, sata = imajlar(w, paket, dosyalar=dosyalar)
    with boot(w, usb[0], nvme, sata, klavye='ps2', ag_aygitlari=('-nic', 'none')) as (q, p, ser):
        c = UreticiKonsolu(w, q, p, ser)
        for komut in ('mkdir /ev/veri/runtime',
                      'cp /ev/veri/kesirli.kem /ev/veri/runtime/kem_kesirli.kem',
                      'mkdir /ev/veri/drivers', 'mkdir /ev/veri/drivers/ag',
                      'cp /ev/veri/bayt.kem /ev/veri/drivers/ag/bayt.kem'):
            c.run(komut)
        for ad in ('alt', 'tek', 'tam'):
            def sonuc(ham):
                if ad == 'alt':
                    assert re.fullmatch(rb'\d+\n\d+\n42\n\[olc.elf pid=\d+ cikis=0\]\n', ham), ham[-120:]
                else:
                    # Tam birim kesirli modülüyle genel tahsis sınırına ulaşıyor.
                    tani = tek.stderr if ad == 'tek' else b'PANIK: bellek bitti\n'
                    assert re.fullmatch(re.escape(tani) + rb'\[olc.elf pid=\d+ cikis=3\]\n', ham), (
                        ad, len(ham), len(tani), ham[:80], ham[-80:])
            c.kaynak = {'tek': PARCA, 'tam': sade}.get(ad)
            c.run('calistir /ev/bin/olc.elf ' + ad, sonuc)
            c.kaynak = None

        def buyuk(ham):
            m = re.fullmatch(rb'ir_elf: desteklenmeyen IR\n(\d+)\n([^\n]+)\n\[ir.elf pid=\d+ cikis=1\]\n', ham)
            assert m and int(m[1]) == tam.index(engel) and m[2] == engel, ham
            print('ÖZ RET', d, int(m[1]), m[2].decode(), flush=True)

        def bozuk(ham):
            assert re.fullmatch(rb'ir_elf: desteklenmeyen IR\n65536\nbeklenmeyen\n'
                                rb'\[ir.elf pid=\d+ cikis=1\]\n', ham), ham

        def fazla(ham):
            assert re.fullmatch(rb'ir_elf: IR boyut siniri asildi\n\[ir.elf pid=\d+ cikis=1\]\n', ham), ham

        def gecerli(ham):
            assert re.fullmatch(rb'ELF bayt, heap, tik\n(\d+\n){3}\[ir.elf pid=\d+ cikis=0\]\n', ham), ham

        c.run('calistir /ev/bin/ir.elf /ev/veri/konak.ll /ev/yeni.elf', buyuk)
        olcumler, tikler = [], []

        def say(ham):
            m = re.fullmatch(rb'ir_elf: desteklenmeyen IR\n(\d+)\n([^\n]+)\n(\d+)\n(\d+)\n(\d+)\n'
                             rb'\[say.elf pid=\d+ cikis=1\]\n', ham)
            assert m and int(m[1]) == tam.index(engel) and m[2] == engel, ham
            ilk, son, tepe = map(int, m.groups()[2:])
            tikler.append((once, ilk, son, c.sayi('kem_tik')))
            olcumler.append(((son-ilk)*10, tepe))

        for _ in range(3):
            once = c.sayi('kem_tik')
            c.run('calistir /ev/bin/say.elf /ev/veri/konak.ll /ev/yeni.elf', say)
        konuk_olc(d, 'x86_64', olcumler, len(tam) + 266240 + 168192, 8388608, tikler=tikler)
        c.run('calistir /ev/bin/ir.elf /ev/veri/tam.ll /ev/sinir.elf', gecerli)
        c.run('calistir /ev/bin/ir.elf /ev/veri/uzun.ll /ev/uzun.elf', gecerli)
        c.run('calistir /ev/bin/ir.elf /ev/veri/bozuk.ll /ev/bozuk.elf', bozuk)
        c.run('calistir /ev/bin/ir.elf /ev/veri/fazla.ll /ev/fazla.elf', fazla)
        def simge_red(ham):
            assert re.fullmatch(re.escape(simge_tani) + rb'\[ir.elf pid=\d+ cikis=1\]\n', ham), ham[:140]

        def calisti(ham):
            assert re.fullmatch(rb'\[simge.elf pid=\d+ cikis=42\]\n', ham), ham[:140]

        c.run('calistir /ev/bin/ir.elf /ev/veri/simge.ll /ev/simge.elf', gecerli)
        c.run('calistir /ev/simge.elf', calisti)
        c.run('calistir /ev/bin/ir.elf /ev/veri/cok.ll /ev/cok.elf', simge_red)
        c.shutdown()
    fat = Fat(usb[1].read())
    adlar = {ad.lower() for ad in fat.directory(fat.root)}
    assert 'simge.elf' in adlar and 'cok.elf' not in adlar
    assert {'bozuk.elf', 'fazla.elf', 'yeni.elf', 'tek.elf', 'tam.elf'}.isdisjoint(adlar)
    assert icerik(fat, 'veri/konak.ll') == tam
    assert icerik(fat, 'alt.ll') == llvm(alt)
    assert icerik(fat, 'uzun.elf') == icerik(fat, 'sinir.elf') == icerik(fat, 'alt.elf')
    assert icerik(fat, 'veri/runtime/kem_kesirli.kem') == dosyalar['kesirli.kem']
    assert icerik(fat, 'veri/drivers/ag/bayt.kem') == dosyalar['bayt.kem']
    print('D56 OZ', d, len(PARCA.read_bytes()), len(birim.read_bytes()), len(tam),
          'tek', tek.stderr.splitlines()[0], 'yorumsuz', sade.stat().st_size, 'tahsis reddi, alt 42, 64 KiB ve 131073 bayt OK')


if __name__ == '__main__':
    kos(Path(sys.argv[1]).resolve(), Path(sys.argv[2]))
