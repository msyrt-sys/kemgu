"""İki bootstrap yolunun süre, tepe RSS ve LLVM IR büyüklüklerini ölçer."""
import argparse
import json
import os
from pathlib import Path
import re
import subprocess
import time

from birim_uret import uret

OLCUTLER = ('saniye','rss_kib','ir_satir','en_buyuk_ir')
BAS = '<!-- derleme-olcum-bas -->'
SON = '<!-- derleme-olcum-son -->'


# [D-844] G25: süre TEK ölçümle eşiğe vuruluyordu → CI'da aynı çıktı (IR 105 777 satır, RSS eşit) için
# 20000 satırlık kemgu 0.26-0.40 sn oynadı ve 0.39 tavanı rastgele kırmızı verdi (#312). Kısa koşan
# derleyici (kemgu) TEKRAR kez ölçülür, EN KÜÇÜK süre alınır (gürültü yalnız ekler; en küçüğü işin
# kendisine en yakındır). RSS en BÜYÜĞÜ (muhafazakâr). codegen tek koşu: tavanı geniş, koşusu uzun.
TEKRAR = {'kemgu': 3, 'codegen': 1}

# [D-884] G26: min-of-3 de YETMEDİ (CI #351: `20000 kemgu saniye 0.3916 > 0.39`; aynı koşumda codegen 5000
# birimi 0.39 sn, Spark'ta 0.137 → koşucu TUTARLI biçimde ~2.5-3x yavaştı, IR/RSS birebir). Mutlak saniye
# koşucunun hızını ölçüyor, derleyicinin değil. İki değişiklik:
#   (1) Mutlak süre tavanı aşımı RAPORLANIR; kapı yalnız tavanın SURE_GENIS katını aşınca düşer (felaket ağı:
#       10x yavaşlama yine yakalanır, 3x'e kadar yavaş koşucu yakalanmaz).
#   (2) ÖLÇEKLEME: süre(20000)/süre(5000) aynı koşumda iki ölçümün oranıdır → koşucu hızı sadeleşir.
#       Doğrusal derleme ≈ 4-6 (ölçüldü: Spark kemgu 5.5 · codegen 5.1; CI kemgu 4.7 · codegen 5.9);
#       karesel bir gerileme ≈ 16. Tavan 10 ikisini ayırır. IR/RSS tavanları DEĞİŞMEDİ (deterministik).
SURE_GENIS = 3.0
OLCEK_TAVAN = 10.0
OLCEK_BIRIM = ('5000', '20000')


# [D-986] 1.0 H0 ölçütü (belgeler/KEMGU_1.0_Hedefi.md): kabukta self tepe belleği ≤ 1,25 × C. AYNI koşuda ölçülen C'ye
# göre, bu yüzden mimariye/koşucuya bağlı sabit sayı değildir.
C_BELLEK_KATI = 1.25


def c_bellek_hatalari(satirlar, kat=C_BELLEK_KATI, birim='kabuk'):
    r={s['derleyici']: s['rss_kib'] for s in satirlar if s['birim']==birim}
    if set(r)!={'kemgu','codegen'}:
        return [f'{birim}: iki derleyicinin bellek ölçümü yok ({sorted(r)})']
    if r['codegen']>r['kemgu']*kat:
        return [f"{birim} codegen/kemgu bellek {r['codegen']/r['kemgu']:.2f} > {kat}"]
    return []


def olcek_hatalari(satirlar, tavan=OLCEK_TAVAN):
    """Derleyici başına süre(20000)/süre(5000) oranı tavanı aşıyorsa hata satırları."""
    hatalar=[]
    for derleyici in ('kemgu','codegen'):
        s={r['birim']:r['saniye'] for r in satirlar if r['derleyici']==derleyici}
        kucuk,buyuk=(s.get(b) for b in OLCEK_BIRIM)
        if not kucuk or not buyuk:
            hatalar.append(f'ölçekleme {derleyici}: {OLCEK_BIRIM} ölçümü eksik')
            continue
        oran=buyuk/kucuk
        if oran>tavan:
            hatalar.append(f'ölçekleme {derleyici} süre({OLCEK_BIRIM[1]})/süre({OLCEK_BIRIM[0]}) {oran:.2f} > {tavan}')
    return hatalar


def _olcek_oz_sinama():
    # Ölçekleme denetiminin KENDİSİ ayırt edici mi: doğrusal geçer, karesel düşer, eksik ölçüm düşer.
    def sat(k,b): return [dict(birim='5000',derleyici=d,saniye=k) for d in ('kemgu','codegen')]+\
                         [dict(birim='20000',derleyici=d,saniye=b) for d in ('kemgu','codegen')]
    assert olcek_hatalari(sat(0.03,0.16))==[]
    assert len(olcek_hatalari(sat(0.03,0.48)))==2
    assert len(olcek_hatalari([]))==2


def olc(derleyici, kaynak, dizin):
    ir = dizin/f'{derleyici}-{kaynak.stem}.ll'
    sure = ir.with_suffix('.time')
    gecen=None
    rss=0
    for _ in range(TEKRAR[derleyici]):
        with ir.open('wb') as f:
            bas=time.perf_counter()
            subprocess.run(['/usr/bin/time','-v','-o',str(sure),f'build/{derleyici}',
                            '--llvm','--mimari','x86_64-none',str(kaynak)],
                           stdout=f,env=dict(os.environ,LC_ALL='C'),check=True)
            g=time.perf_counter()-bas
        gecen=g if gecen is None else min(gecen,g)
        rss=max(rss,int(re.search(r'Maximum resident set size \(kbytes\): (\d+)',sure.read_text(encoding='utf-8'))[1]))
    boy=en_buyuk=0
    ad=buyuk_ad=None
    with ir.open(encoding='utf-8') as f:
        for toplam,line in enumerate(f,1):
            if line.startswith('define '):
                ad=re.search(r'@([^ (]+)\(',line)[1]
                boy=0
            if ad is not None:
                boy+=1
                if line.startswith('}'):
                    if boy>en_buyuk:
                        en_buyuk, buyuk_ad=boy,ad
                    ad=None
    assert en_buyuk>0 and toplam>=en_buyuk and rss>0
    return dict(saniye=round(gecen,4),rss_kib=rss,ir_satir=toplam,
                en_buyuk_ir=en_buyuk,en_buyuk_islev=buyuk_ad)


def tablo(satirlar):
    txt=['## Derleme büyüme ölçümü','',
         '| Birim | Kaynak satırı | Derleyici | Süre (s) | Tepe RSS (KiB) | IR satırı | En büyük işlev (IR satırı) |',
         '|---|---:|---|---:|---:|---:|---|']
    for r in satirlar:
        txt.append('| {birim} | {kaynak_satiri} | {derleyici} | {saniye:.4f} | {rss_kib} | {ir_satir} | {en_buyuk_islev} ({en_buyuk_ir}) |'.format(**r))
    return '\n'.join(txt)


def rapor_yaz(yol,icerik):
    once=yol.read_text(encoding='utf-8') if yol.exists() else ''
    bolum=BAS+'\n'+icerik+'\n'+SON
    if BAS in once:
        a=once.index(BAS)
        b=once.index(SON,a)+len(SON)
        yeni=once[:a]+bolum+once[b:]
    else:
        yeni=once.rstrip()+'\n\n'+bolum+'\n'
    gecici=yol.with_name(yol.name+f'.{os.getpid()}.tmp')
    gecici.write_text(yeni,encoding='utf-8')
    gecici.replace(yol)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('cekirdek',type=Path)
    p.add_argument('dizin',type=Path)
    p.add_argument('--esikler',type=Path,default=Path('test/olcum/esikler.json'))
    # [D-767] Varsayılan rapor ÖLÇÜM DİZİNİNE: kapı her koşumda izlenen
    # otomasyon/chatgpt/codex16_bulgular.md'yi yeniden yazıyordu (kirli ağaç).
    # Belgeyi bilerek güncellemek için: --rapor otomasyon/chatgpt/codex16_bulgular.md
    p.add_argument('--rapor',type=Path,default=None)
    a=p.parse_args()
    a.dizin.mkdir(parents=True,exist_ok=True)
    kaynaklar={}
    for n in (5000,10000,20000):
        kaynak=a.dizin/f'surucu_{n}.kem'
        uret(n,kaynak)
        kaynaklar[str(n)]=kaynak
    kaynaklar['kabuk']=a.cekirdek
    esikler=json.loads(a.esikler.read_text(encoding='utf-8'))
    _olcek_oz_sinama()
    satirlar=[]
    hatalar=[]
    uyarilar=[]
    for ad,kaynak in kaynaklar.items():
        n=len(kaynak.read_text(encoding='utf-8').splitlines())
        for derleyici in ('kemgu','codegen'):
            r=olc(derleyici,kaynak,a.dizin)
            satirlar.append(dict(birim=ad,kaynak_satiri=n,derleyici=derleyici,**r))
            for olcut in OLCUTLER:
                tavan=esikler[ad][derleyici][olcut]
                if olcut=='saniye':
                    if r[olcut]>tavan*SURE_GENIS:
                        hatalar.append(f'{ad} {derleyici} saniye {r[olcut]} > {tavan}x{SURE_GENIS:g} (felaket ağı)')
                    elif r[olcut]>tavan:
                        uyarilar.append(f'{ad} {derleyici} saniye {r[olcut]} > {tavan} (yalnız rapor: koşucu hızına duyarlı, G26)')
                elif r[olcut]>tavan:
                    hatalar.append(f'{ad} {derleyici} {olcut} {r[olcut]} > {tavan}')
    hatalar+=olcek_hatalari(satirlar)
    hatalar+=c_bellek_hatalari(satirlar)
    # [D-943] G52: self-host `--check` tepe RSS'i (kabuk çekirdeği). Modül gövdesi denetimi modül başına
    # bölge-kapalı işlevde → her modülün Ayr'ı dönüşte serbest (ölçüldü: 190 → 101 MB). Bu ölçüm o
    # serbestliği ayırt eder: modül başına bölge kapanırsa RSS tavanı aşar.
    kc=esikler['kabuk_check']['codegen']['rss_kib']
    sure=a.dizin/'codegen-kabuk-check.time'
    subprocess.run(['/usr/bin/time','-v','-o',str(sure),'build/codegen','--check','--mimari','x86_64-none',
                    str(a.cekirdek)],stdout=subprocess.DEVNULL,env=dict(os.environ,LC_ALL='C'),check=True)
    krss=int(re.search(r'Maximum resident set size \(kbytes\): (\d+)',sure.read_text(encoding='utf-8'))[1])
    print(f'kabuk --check codegen rss_kib {krss} (tavan {kc})',flush=True)
    if krss>kc:
        hatalar.append(f'kabuk_check codegen rss_kib {krss} > {kc}')
    (a.dizin/'olcum.json').write_text(json.dumps(satirlar,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    metin=tablo(satirlar)
    print(metin,flush=True)
    # [D-767] EVREN bulgusu: KIRMIZI durumda da değerler rapora yazılır.
    rapor_yaz(a.rapor or (a.dizin/'rapor.md'),metin)
    for u in uyarilar:
        print('⚠ '+u,flush=True)
    if hatalar:
        raise SystemExit('DERLEME RED\n'+'\n'.join(hatalar))


if __name__ == '__main__':
    main()
