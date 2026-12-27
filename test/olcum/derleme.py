"""Derleyicinin süre, tepe RSS ve LLVM IR büyüklüklerini ölçer.

Göreli sınırların tabanı TOHUM derleyicisidir (`build/kurucu`: depodaki tohumdan aynı bayraklarla kurulan önceki
KEMGU). Aynı koşuda ölçüldüğü için sonuç makine hızına bağlı değildir. Tohum tazelenince taban da tazelenir:
tazeleyen, eski ve yeni oranı karar satırına yazar.

[G210] Tohum tabanı her tazelemede kaydığı için küçük yavaşlamalar birikir. İkinci taban sabittir: süre, aynı koşuda ve aynı
çekirdekte ölçülen dondurulmuş bir C iş biriminin (`is_birimi.c`) süresine oranlanır ve `sure_taban.json`daki sayıyla
karşılaştırılır. Sayı yalnız `--sabit-taban-yaz` ile değişir; büyüten, nedenini karar satırına yazar."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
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
TEKRAR = 3

# [D-884] G26: min-of-3 de YETMEDİ (CI #351: `20000 kemgu saniye 0.3916 > 0.39`; aynı koşumda codegen 5000
# birimi 0.39 sn, Spark'ta 0.137 → koşucu TUTARLI biçimde ~2.5-3x yavaştı, IR/RSS birebir). Mutlak saniye
# koşucunun hızını ölçüyor, derleyicinin değil. İki değişiklik:
#   (1) Mutlak süre tavanı aşımı RAPORLANIR; kapı yalnız tavanın SURE_GENIS katını aşınca düşer (felaket ağı:
#       10x yavaşlama yine yakalanır, 3x'e kadar yavaş koşucu yakalanmaz).
#   (2) ÖLÇEKLEME: süre(20000)/süre(5000) aynı koşumda iki ölçümün oranıdır → koşucu hızı sadeleşir
#       (`sure_hatalari`; doğrusal = 4, karesel ≈ 16). IR/RSS tavanları DEĞİŞMEDİ (deterministik).
SURE_GENIS = 3.0


# [D-986/D-1018] 1.0 H0 bellek ölçütü: kabukta tepe bellek ≤ 1,25 × taban. C derleyicisi çıkarılırken KEMGU'nun
# C'ye oranı ölçülmüş ve 1,25'in altında kalmıştı; o günkü derleyici bugünkü ilk tabandır.
BELLEK_KATI = 1.25


def tepe_rss(komut, dosya):
    subprocess.run(['/usr/bin/time','-v','-o',str(dosya),*komut],stdout=subprocess.DEVNULL,
                   env=dict(os.environ,LC_ALL='C'),check=True)
    return int(re.search(r'Maximum resident set size \(kbytes\): (\d+)',dosya.read_text(encoding='utf-8'))[1])


# [D-987] 1.0 H0 süre ölçütleri. Mutlak saniye değil ORAN: aynı koşuda iki süreç DÖNÜŞÜMLÜ ölçülür. Ölçü CPU süresidir
# (kullanıcı + çekirdek; duvar saati paylaşılan makinede sıra bekleme süresini sayar). Gürültü yalnız EKLER → her ölçünün
# en küçüğü alınır; sınır aşılırsa en çok SURE_TUR tur daha ölçülüp en küçükler birleştirilir. Gerçek bir yavaşlama tur
# sayısıyla kaybolmaz, tek seferlik gürültü kaybolur.
# En küçüklerin oranı tek başına YETMEDİ (CI #512: aynı ikililer bir koşuda 0,80, ötekinde 1,08): paylaşılan koşucunun
# hızı ölçüm sırasında kayınca C'nin en küçüğü hızlı, KEMGU'nunki yavaş döneme düşüyor. İkinci kestirim art arda iki
# koşunun oranlarının ORTANCASIDIR (iki taraf aynı dönemi görür). İki kestirimin küçüğü alınır; gerçek yavaşlama ikisinde
# de görünür.
SURE_KATI = 1.15         # kabuk: derleyici ≤ 1,15 × tohum derleyicisi
# GitHub'ın paylaşılan koşucusunda `--check` oranı koşucunun hızına bağlı oynuyor (2026-12-23, son 34 Linux koşumu: 0,79–1,19;
# yavaş koşucularda ortanca 1,04). Orada YALNIZ `--check` tavanı 1,4'tür. Küçük yavaşlamayı yerel tam takım görür.
SURE_KATI_PAYLASILAN = 1.4
SELF_OLCEK_TAVAN = 4.5   # sentetik 20000/5000 satır (doğrusal = 4)
SURE_TUR, SURE_TEKRAR = 5, 5


def sure_kati(kip, ortam=os.environ):
    if kip=='--check' and ortam.get('RUNNER_ENVIRONMENT')=='github-hosted':
        return SURE_KATI_PAYLASILAN
    return SURE_KATI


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
    assert sure_kati('--check',paylasilan)==1.4 and sure_kati('--llvm',paylasilan)==1.15
    assert sure_kati('--check',{})==sure_kati('--check',{'RUNNER_ENVIRONMENT':'self-hosted'})==1.15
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
        taban=['build/kurucu',kip,*ek]
        for ad,pay,payda,tavan in ((f'kabuk {kip} süre yeni/tohum',self_+[kabuk],taban+[kabuk],sure_kati(kip)),
                                   (f'ölçek {kip} 20000/5000',self_+[buyuk],self_+[kucuk],SELF_OLCEK_TAVAN)):
            oran,a,b=oran_olc(pay,payda,tavan)
            print(f'{ad}: {oran:.2f} (tavan {tavan}; {a:.3f}/{b:.3f} sn CPU)',flush=True)
            if oran>tavan:
                hatalar.append(f'{ad} {oran:.2f} > {tavan}')
    return hatalar


# [G210] Oran işlemci türüne bağlıdır → taban işlemci türü başınadır. Tabanı yazılmamış işlemcide (CI koşucuları) ölçü
# yalnız raporlanır; orada tohum tabanı ve ölçekleme kapısı koşar.
SABIT_KATI = 1.15
SABIT_TABAN = Path('test/olcum/sure_taban.json')
IS_BIRIMI = Path('test/olcum/is_birimi.c')


def hizli_cekirdekler():
    """İzinli çekirdeklerden en hızlı türdekiler ve türün adı (hızlı ve yavaş çekirdek karışık makinelerde oran değişir)."""
    tur={}
    n=None
    for satir in Path('/proc/cpuinfo').read_text(encoding='utf-8').splitlines():
        ad,_,deger=(p.strip() for p in satir.partition(':'))
        if ad=='processor':
            n=int(deger)
            tur[n]=platform.machine()
        elif ad in ('CPU implementer','CPU part','model name') and n is not None:
            tur[n]+=' '+deger
    def guc(i):
        d=Path(f'/sys/devices/system/cpu/cpu{i}')
        for y in (d/'cpu_capacity',d/'cpufreq/cpuinfo_max_freq'):
            if y.exists():
                return int(y.read_text())
        return 0
    izinli=sorted(os.sched_getaffinity(0))
    ad=tur[max(izinli,key=guc)]
    return ad,[i for i in izinli if tur[i]==ad]


def sabit_oran(kabuk, dizin, kip, taban, derleyici='build/codegen'):
    birim=dizin/'is_birimi'
    if not birim.exists():
        subprocess.run(['clang','-std=c11','-O2','-Wall','-Wextra','-Wpedantic',str(IS_BIRIMI),'-o',str(birim)],check=True)
    _,cekirdek=hizli_cekirdekler()
    once=os.sched_getaffinity(0)
    sayac=0
    def olcer(komut):   # bir çiftin iki yarısı aynı çekirdekte, çiftler sırayla bütün hızlı çekirdeklerde
        nonlocal sayac
        os.sched_setaffinity(0,{cekirdek[sayac//2%len(cekirdek)]})
        sayac+=1
        return cpu_olc(komut)
    try:
        return oran_olc([derleyici,kip,'--mimari','x86_64-none',kabuk],[str(birim)],taban*SABIT_KATI,olcer)
    finally:
        os.sched_setaffinity(0,once)


def sabit_hatalari(kabuk, dizin, yaz=False, derleyici='build/codegen'):
    veri=json.loads(SABIT_TABAN.read_text(encoding='utf-8'))
    karma=hashlib.sha256(IS_BIRIMI.read_bytes().replace(b'\r\n',b'\n')).hexdigest()
    if veri['is_birimi_sha256']!=karma and not yaz:
        return [f'{IS_BIRIMI} değişti: {SABIT_TABAN} sayıları geçersiz']
    ad,_=hizli_cekirdekler()
    taban={} if yaz else veri['taban'].get(ad,{})
    hatalar=[]
    olculen={}
    for kip in ('--llvm','--check'):
        t=taban.get(kip)
        # Taban yoksa bütün turlar ölçülür (0: tavanın altına hiç inmez).
        oran,a,b=sabit_oran(kabuk,dizin,kip,t or 0,derleyici)
        olculen[kip]=round(oran,3)
        son=f'taban {t}, tavan {t*SABIT_KATI:.2f}' if t else f'"{ad}" için taban yok, yalnız rapor'
        print(f'kabuk {kip} süre/iş birimi: {oran:.2f} ({son}; {a:.3f}/{b:.3f} sn CPU)',flush=True)
        if t and oran>t*SABIT_KATI:
            hatalar.append(f'kabuk {kip} süre/iş birimi {oran:.2f} > {t} x {SABIT_KATI}')
    if yaz:
        if veri['is_birimi_sha256']!=karma:
            veri=dict(is_birimi_sha256=karma,taban={})
        veri['taban'][ad]=olculen
        SABIT_TABAN.write_text(json.dumps(veri,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    return hatalar


def olc(kaynak, dizin, derleyici='codegen'):
    ir = dizin/f'{derleyici}-{kaynak.stem}.ll'
    sure = ir.with_suffix('.time')
    gecen=None
    rss=0
    for _ in range(TEKRAR):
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
    p.add_argument('--sabit-taban-yaz',action='store_true')
    a=p.parse_args()
    a.dizin.mkdir(parents=True,exist_ok=True)
    kaynaklar={}
    for n in (5000,10000,20000):
        kaynak=a.dizin/f'surucu_{n}.kem'
        uret(n,kaynak)
        kaynaklar[str(n)]=kaynak
    kaynaklar['kabuk']=a.cekirdek
    esikler=json.loads(a.esikler.read_text(encoding='utf-8'))
    _oran_oz_sinama()
    satirlar=[]
    hatalar=[]
    uyarilar=[]
    for ad,kaynak in kaynaklar.items():
        n=len(kaynak.read_text(encoding='utf-8').splitlines())
        r=olc(kaynak,a.dizin)
        satirlar.append(dict(birim=ad,kaynak_satiri=n,derleyici='codegen',**r))
        for olcut in OLCUTLER:
            tavan=esikler[ad]['codegen'][olcut]
            if olcut=='saniye':
                if r[olcut]>tavan*SURE_GENIS:
                    hatalar.append(f'{ad} saniye {r[olcut]} > {tavan}x{SURE_GENIS:g} (felaket ağı)')
                elif r[olcut]>tavan:
                    uyarilar.append(f'{ad} saniye {r[olcut]} > {tavan} (yalnız rapor: koşucu hızına duyarlı, G26)')
            elif r[olcut]>tavan:
                hatalar.append(f'{ad} {olcut} {r[olcut]} > {tavan}')
    # [D-943] G52: `--check` tepe RSS'i (kabuk çekirdeği). Modül gövdesi denetimi modül başına bölge-kapalı işlevde →
    # her modülün Ayr'ı dönüşte serbest (ölçüldü: 190 → 101 MB). Modül başına bölge kapanırsa RSS tavanı aşar.
    kc=esikler['kabuk_check']['codegen']['rss_kib']
    for kip in ('--llvm','--check'):
        yeni,taban=(tepe_rss([d,kip,'--mimari','x86_64-none',str(a.cekirdek)],a.dizin/f'{Path(d).name}{kip}.time')
                    for d in ('build/codegen','build/kurucu'))
        print(f'kabuk {kip} rss_kib {yeni} (tohum {taban})',flush=True)
        if yeni>taban*BELLEK_KATI:
            hatalar.append(f'kabuk {kip} bellek yeni/tohum {yeni/taban:.2f} > {BELLEK_KATI}')
        if kip=='--check' and yeni>kc:
            hatalar.append(f'kabuk_check rss_kib {yeni} > {kc}')
    hatalar+=sabit_hatalari(str(a.cekirdek),a.dizin,a.sabit_taban_yaz)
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
