"""Kuyruk uygulaması tek kaynaktır. Geçici başlığa yalnız gözlem ve buluşma ekle."""
from pathlib import Path
import re
import subprocess


def kuyruk_derle(w, cc, *, deney):
    kaynak = Path('test/bare_metal/smp_queue_arm.c').read_text(encoding='utf-8')
    for yer, ek in [('sonraki_is = i + 1;', 'pi_kaydet(i);'),
                    ('satir_temizle_gecersiz(ben_hazir);', 'if (!pi_ilk_isler()) return;')]:
        if kaynak.count(yer) != 1:
            raise ValueError('Kuyruk gözlem noktası değişti: '+yer)
        kaynak = kaynak.replace(yer, yer+' '+ek)
    (w/'pi_kuyruk.h').write_text(kaynak, encoding='utf-8')
    asm = w/'kuyruk.s'
    subprocess.run([*cc[:-1], '-mgeneral-regs-only', '-I', w, '-S', 'boot/rpi/kuyruk.c',
                    '-o', asm], check=True)
    satirlar = asm.read_text(encoding='utf-8').splitlines()
    # Derleyici aynı yazmaçları ve dalları seçmiş olmalı. Yalnız eşleşmiş
    # önbellek bakımı ve hemen arkasındaki DSB yerinde NOP yapılır.
    yerler = [i for i, s in enumerate(satirlar) if re.fullmatch(r'\s*dc\s+(?:civac|ivac),.*', s)]
    if not yerler:
        raise ValueError('Kuyrukta önbellek bakımı yok')
    for i in yerler:
        if satirlar[i+1].split() != ['dsb', 'sy']:
            raise ValueError('DC sonrası DSB bulunamadı')
        if deney:
            satirlar[i:i+2] = ['\tnop', '\tnop']
    # PSCI ve iki çekirdekli giriş bağlayıcıda atılır. Etiket yaşayan iş döngüsünde.
    bas = next(i for i, s in enumerate(satirlar) if s.startswith('kuyrugu_isle:'))
    satirlar.insert(next(i for i in yerler if i > bas), '.global pi_ilk_dc\npi_ilk_dc:')
    asm.write_text('\n'.join(satirlar)+'\n', encoding='utf-8')
    subprocess.run([*cc[:3], '-c', asm, '-o', w/'kuyruk.o'], check=True)
