"""İki bootstrap yolunun süre, tepe RSS ve LLVM IR büyüklüklerini ölçer."""
import argparse
import json
import os
from pathlib import Path
import re
import resource
import statistics
import subprocess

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


def tepe_rss(komut, dosya):
    subprocess.run(['/usr/bin/time','-v','-o',str(dosya),*komut],stdout=subprocess.DEVNULL,
                   env=dict(os.environ,LC_ALL='C'),check=True)
    return int(re.search(r'Maximum resident set size \(kbytes\): (\d+)',dosya.read_text(encoding='utf-8'))[1])


def c_bellek_hatalari(satirlar, kat=C_BELLEK_KATI, birim='kabuk'):
    r={s['derleyici']: s['rss_kib'] for s in satirlar if s['birim']==birim}
    if set(r)!={'kemgu','codegen'}:
        return [f'{birim}: iki derleyicinin bellek ölçümü yok ({sorted(r)})']
    if r['codegen']>r['kemgu']*kat:
        return [f"{birim} codegen/kemgu bellek {r['codegen']/r['kemgu']:.2f} > {kat}"]
    return []


# [D-987] 1.0 H0 süre ölçütleri. Mutlak saniye değil ORAN: aynı koşuda iki süreç DÖNÜŞÜMLÜ ölçülür. Ölçü CPU süresidir
# (kullanıcı + çekirdek; duvar saati paylaşılan makinede sıra bekleme süresini sayar). Gürültü yalnız EKLER → her ölçünün
# en küçüğü alınır; sınır aşılırsa en çok SURE_TUR tur daha ölçülüp en küçükler birleştirilir. Gerçek bir yavaşlama tur
# sayısıyla kaybolmaz, tek seferlik gürültü kaybolur.
# En küçüklerin oranı tek başına YETMEDİ (CI #512: aynı ikililer bir koşuda 0,80, ötekinde 1,08): paylaşılan koşucunun
# hızı ölçüm sırasında kayınca C'nin en küçüğü hızlı, KEMGU'nunki yavaş döneme düşüyor. İkinci kestirim art arda iki
# koşunun oranlarının ORTANCASIDIR (iki taraf aynı dönemi görür). İki kestirimin küçüğü alınır; gerçek yavaşlama ikisinde
# de görünür.
C_SURE_KATI = 1.0        # kabuk: KEMGU ≤ C (C de -O2: build/kemgu_o2)
# GitHub'ın paylaşılan koşucusunda `--check` oranı koşucunun hızına bağlı oynuyor (2026-12-23, son 34 Linux koşumu: 0,79–1,19;
# 11'i 1,0'ı aştı, ikisi main'de; yavaş koşucularda ortanca 1,04). Orada YALNIZ `--check` tavanı 1,25'tir (sahip kararı).
# Ölçüt değişmedi: Spark'ta ve kendi koşucumuzda 1,0. Bedel: CI %25'ten küçük yavaşlamayı görmez, onu yerel tam takım görür.
C_SURE_KATI_PAYLASILAN = 1.25
SELF_OLCEK_TAVAN = 4.5   # sentetik 20000/5000 satır (doğrusal = 4)
SURE_TUR, SURE_TEKRAR = 5, 5


def c_sure_kati(kip, ortam=os.environ):
    if kip=='--check' and ortam.get('RUNNER_ENVIRONMENT')=='github-hosted':
        return C_SURE_KATI_PAYLASILAN
    return C_SURE_KATI


def cpu_simdi():
    r=resource.getrusage(resource.RUSAGE_CHILDREN)
    return r.ru_utime+r.ru_stime


def cpu_olc(komut):
    once=cpu_simdi()
    subprocess.run(komut,stdout=subprocess.DEVNULL,check=True)
    return cpu_simdi()-once


def oran_olc(pay, payda, tavan, olcer=cpu_olc, tur=SURE_TUR, tekrar=SURE_TEKRAR):
    """min(en küçüklerin oranı, çift oranlarının ortancası); tavanın altına inince ya da tur bitince durur."""
    x=[]
    for _ in range(tur):
        for _ in range(tekrar):
            x.append((olcer(pay),olcer(payda)))
        a,b=min(c[0] for c in x),min(c[1] for c in x)
        oran=min(a/b,statistics.median(c[0]/c[1] for c in x))
        if oran<=tavan:
            break
    return oran,a,b


def _oran_oz_sinama():
    # Geniş tavan yalnız paylaşılan koşucuda ve yalnız `--check`te; bilinmeyen ortam sert ölçüte düşer.
    paylasilan={'RUNNER_ENVIRONMENT':'github-hosted'}
    assert c_sure_kati('--check',paylasilan)==1.25 and c_sure_kati('--llvm',paylasilan)==1.0
    assert c_sure_kati('--check',{})==c_sure_kati('--check',{'RUNNER_ENVIRONMENT':'self-hosted'})==1.0
    # Gürültülü ama eşit iki süreç geçer; gerçekten %10 yavaş olan hiçbir turda geçmez.
    dizi=iter([1.3,1.0,1.2,1.1]+[1.0]*96)
    assert oran_olc('a','b',1.0,lambda k: next(dizi),5,2)[0]<=1.0
    assert oran_olc('a','b',1.0,lambda k: 1.1 if k=='a' else 1.0)[0]>1.0
    # Koşucu hızı kayıyor: payda bir kez hızlı dönem görür (0,7), çiftler dengeli → geçer; %10 yavaş olan yine geçmez.
    kayan=[1.0,0.7]+[1.6,1.7]*24
    dizi=iter(kayan)
    assert oran_olc('a','b',1.0,lambda k: next(dizi),5,5)[0]<=1.0
    dizi=iter([v*(1.1 if i%2==0 else 1.0)*(1.7/1.6 if i%2==0 and i>1 else 1.0) for i,v in enumerate(kayan)])
    assert oran_olc('a','b',1.0,lambda k: next(dizi),5,5)[0]>1.0


def sure_hatalari(kabuk, kucuk, buyuk):
    hatalar=[]
    ek=['--mimari','x86_64-none']
    for kip in ('--llvm','--check'):
        self_=['build/codegen',kip,*ek]
        c=['build/kemgu_o2',kip,*ek]
        for ad,pay,payda,tavan in ((f'kabuk {kip} süre KEMGU/C',self_+[kabuk],c+[kabuk],c_sure_kati(kip)),
                                   (f'ölçek {kip} KEMGU 20000/5000',self_+[buyuk],self_+[kucuk],SELF_OLCEK_TAVAN)):
            oran,a,b=oran_olc(pay,payda,tavan)
            print(f'{ad}: {oran:.2f} (tavan {tavan}; {a:.3f}/{b:.3f} sn CPU)',flush=True)
            if oran>tavan:
                hatalar.append(f'{ad} {oran:.2f} > {tavan}')
    return hatalar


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
            bas=cpu_simdi()   # [D-991] duvar saati değil: dolu makinede sıra beklemesi 6x sahte aşım verdi
            subprocess.run(['/usr/bin/time','-v','-o',str(sure),f'build/{derleyici}',
                            '--llvm','--mimari','x86_64-none',str(kaynak)],
                           stdout=f,env=dict(os.environ,LC_ALL='C'),check=True)
            g=cpu_simdi()-bas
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
         '| Birim | Kaynak satırı | Derleyici | CPU süresi (s) | Tepe RSS (KiB) | IR satırı | En büyük işlev (IR satırı) |',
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
    _oran_oz_sinama()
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
    krss,crss=(tepe_rss([d,'--check','--mimari','x86_64-none',str(a.cekirdek)],a.dizin/f'{Path(d).name}-kabuk-check.time')
               for d in ('build/codegen','build/kemgu'))
    print(f'kabuk --check codegen rss_kib {krss} (tavan {kc})',flush=True)
    if krss>kc:
        hatalar.append(f'kabuk_check codegen rss_kib {krss} > {kc}')
    if krss>crss*C_BELLEK_KATI:   # [D-987] H0: `--check` de aynı bellek sınırına tabi
        hatalar.append(f'kabuk --check codegen/kemgu bellek {krss/crss:.2f} > {C_BELLEK_KATI}')
    hatalar+=sure_hatalari(str(a.cekirdek),str(kaynaklar['5000']),str(kaynaklar['20000']))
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
