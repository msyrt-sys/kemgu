"""Üretim derleme yolunda sadece geçici kaynakları ve ölçüm IR'sini değiştir."""
from hashlib import sha256
import os
from pathlib import Path
import re
from unittest.mock import patch

import bellek111
import surec_elf

KOK = Path(__file__).parent
UYG = Path('test/kullanici')
ORTAK = Path('runtime/kullanici/ortak')
EK = dict(s.split('\n', 1) for s in (KOK/'is.kem.in').read_text(encoding='utf-8').split('// --- ')[1:])
ADLAR = ('nc', 'duzenle', 'dosyalar', 'ssh', 'masaustu', 'sunucu')
MASA = ('terminal', 'tarayici', 'izleyici', 'masaustu')
ISINMA = bellek111.ISINMA


def degis(s, eski, yeni):
    if s.count(eski) != 1:
        raise ValueError((eski, s.count(eski)))
    return s.replace(eski, yeni)


def kaynak(w, ad, adet, adim):
    ek = {}
    if ad == 'sunucu':
        return UYG/'sunucu.kem', ek
    if ad in ('ssh', 'dosyalar'):
        s = (UYG/(ad+'.kem')).read_text(encoding='utf-8')
        s = degis(s, 'işlev kullanici_main(', 'işlev olcu_asli(')+'\n'+EK[ad]
        s += f'\nsabit ISINMA111: tam64={ISINMA};\nsabit ADET111: tam64={adet};\n'+bellek111.BOLUM[0]
        if ad == 'ssh':
            for mod, degisim in {
                'ssh_yon': [('ssh_yon_bekle(s,fd,p,maske)', 'hazir140(s,p)'),
                            ('sis_al(fd,s.tampon,n)', '1')],
                'ssh_kanal': [('ssh_yaz(s,b)', 'ilet140(s,b)')],
            }.items():
                m = (ORTAK/('kem_'+mod+'.kem')).read_text(encoding='utf-8')
                for eski, yeni in degisim:
                    m = degis(m, eski, yeni)
                ek[mod] = w/(mod+'.kem')
                ek[mod].write_text(m, encoding='utf-8', newline='')
    else:
        s = bellek111.kaynak(ad, adet)
        if ad == 'masaustu':
            s = degis(s, 'term_yeni("/ev",doğru)', 'term_yeni("/ev",doğru,TERM_SUTUN,TERM_SATIR)')
            s = degis(s, 'term_bolgeleri_birak(&değişken t);\n            ver 0;',
                      '''değişken sonuc140: tam64=izle140(&değişken t,p);
            term_bolgeleri_birak(&değişken t);
            eğer sonuc140!=0 { ver sonuc140; }
            ver hasar140(p);''')+'\n'+EK[ad]
            # İki işi ayrı dış döngülerde ölç. İç döngüde tahliye üretilmez.
            for ad140 in ('terminal', 'tarayici'):
                bas = s.index('olcu_dur(i,p);\n            iken i<ISINMA111+ADET111 {')
                ilk = s.index('{', bas)+1
                son = s.index('i=i+1; olcu_dur(i,p);', ilk)
                govde = s[ilk:son].replace('&değişken t,', 't,')
                s = s[:bas]+f'eğer {ad140}140(&değişken t,p)!=0 {{ ver 12; }}'+s[s.index('}', son)+1:]
                s += f"""
işlev {ad140}140(t: &değişken MasaTerminal,p: tam64) -> tam64 {{
    değişken i: tam64=0;
    iken doğru {{
        olcu_dur(i,p);
        eğer i==SON140 {{ ver 0; }}
        {govde}
        i=i+1;
    }}
    ver 13;
}}
"""
        if ad == 'nc':
            s = degis(s, 'olcu_dur(i,p);\n    iken i<ISINMA111+ADET111 {',
                      'iken doğru { olcu_dur(i,p); eğer i==SON140 { ver 0; }')
            s = degis(s, 'i=i+1; olcu_dur(i,p);', 'i=i+1;')
    s += f'\nsabit SON140: tam64={ISINMA+adet};\n'
    s = degis(s, 'n!=ISINMA111 ve n!=ISINMA111+ADET111',
              f'(n<ISINMA111 veya (n-ISINMA111)%{adim}!=0)')
    yol = w/(ad+'.kem')
    yol.write_text(s, encoding='utf-8', newline='')
    return yol, ek


def zamanla(ir, nesne, arm, *, isinma=0):
    # Yalnız döngü devri. Yeni bölge kurulmadan önce başla, eski bırakılıp
    # sonraki eşik hesaplandığında bitir. İç içe yükseltmeleri ayrıca sayma.
    s = ir.read_text(encoding='utf-8')
    desen = (r'(?m)^  %\d+ = call ptr @kdl_bolge_olustur\(\)\n'
             r'  %\d+ = call ptr @kdl_tahliye_basla\([^}]+?'
             r'  %\d+ = call i64 @kdl_tahliye_esik_sonra\([^\n]+\)')
    def ekle(m):
        return '  %bas140_'+str(m.start())+' = call i64 @an140()\n'+m[0]+f'\n  call void @son140(i64 %bas140_{m.start()})'
    s, n = re.subn(desen, ekle, s)
    assert n == s.count('call i64 @kdl_tahliye_esik_sonra('), n
    saat = ('call i64 asm sideeffect "isb; mrs $0, cntvct_el0", "=r,~{memory}"()'
            if arm else 'call i64 @llvm.readcyclecounter()')
    frekans = ('%f = call i64 asm sideeffect "mrs $0, cntfrq_el0", "=r"()\n  store volatile i64 %f, ptr @hz140'
               if arm else '')
    if not arm and 'declare i64 @llvm.readcyclecounter()' not in s:
        s += '\ndeclare i64 @llvm.readcyclecounter()\n'
    s += f"""
@adet140 = global i64 0
@uzun140 = global i64 0
@ilk140 = global i64 0
@hz140 = global i64 0
define internal i64 @an140() alwaysinline {{
  %v = {saat}
  ret i64 %v
}}
define internal void @son140(i64 %bas) alwaysinline {{
  %son = call i64 @an140()
  %sure = sub i64 %son, %bas
  %a = load volatile i64, ptr @adet140
  %ilk = icmp ult i64 %a, {isinma}
  %yer = select i1 %ilk, ptr @ilk140, ptr @uzun140
  %eski = load volatile i64, ptr %yer
  %buyuk = icmp ugt i64 %sure, %eski
  %yeni = select i1 %buyuk, i64 %sure, i64 %eski
  store volatile i64 %yeni, ptr %yer
  %b = add i64 %a, 1
  store volatile i64 %b, ptr @adet140
  {frekans}
  ret void
}}
"""
    ir.write_text(s, encoding='utf-8', newline='')
    ASIL(ir, nesne, arm)


ASIL = surec_elf.ir_nesne


def bellek_denetle():
    bilgi = Path('/proc/meminfo')
    if bilgi.exists() and int(bilgi.read_text().split('MemAvailable:')[1].split()[0]) < 10*1024**2:
        raise RuntimeError('Derleme için 10 GiB kullanılabilir bellek gerekli')


def derle(w, arm, ad, adet, adim, tahliye):
    bellek_denetle()
    kaynak_yol, ek = kaynak(w, ad, adet, adim)
    if ad == 'sunucu' and not tahliye:
        yalin = w/'sunucu.kem'
        yalin.write_text(degis(kaynak_yol.read_text(encoding='utf-8'), 'kem_tahliye_esik_ayarla(0);', ''),
                         encoding='utf-8', newline='')
        kaynak_yol = yalin
    if ad == 'dosyalar':
        # Geçici giriş de üretimin eşiğini kullansın. Yalın karşılaştırmada
        # çalışma zamanı bağlı olmadığından eşiği ayarlayacak çağrı yoktur.
        s = kaynak_yol.read_text(encoding='utf-8')
        once, giris = s.rsplit('işlev kullanici_main(', 1)
        esik = 'kem_tahliye_esik_ayarla(0);'
        once = degis(once, esik, '')
        if tahliye and esik not in giris:
            giris = giris.replace('{', '{\n    '+esik, 1)
        kaynak_yol.write_text(once+'işlev kullanici_main('+giris, encoding='utf-8', newline='')
    elf = w/(('t' if tahliye else 'b')+str(ADLAR.index(ad))+'.elf')
    surum = sha256(Path(__file__).read_bytes()).hexdigest()[:16]
    with patch.object(surec_elf, 'TAHLIYELI', {ad} if tahliye else set()), \
         patch.object(surec_elf, 'ir_nesne', zamanla if tahliye else ASIL), \
         patch.dict(os.environ, KEMGU_ELF_ONBELLEK_KOK='build/omur140-'+surum):
        surec_elf.derle('build/codegen', kaynak_yol, elf, arm=arm, **ek)
    return elf
