"""Kayıt denetiminin sürücü mk'leri kuralını küçük Makefile'larla sınar."""
from pathlib import Path
import tempfile

from kayit_denetimi import SURUCU_MK, surucu_disarida
from make_tarifleri import tarifleri_oku

KOK_MK = """\
.PHONY: test_tumu calistir_kok calistir_semsiye calistir_yanlis_dosya
test_tumu: calistir_kok calistir_yanlis_dosya
test_surucu_genis: calistir_semsiye
test_dayaniklilik:
\t+@$(MAKE) -k -f Makefile -f tests/drivers/Makefile.drivers dalga84-uzun
calistir_kok:
\t@echo kok
calistir_semsiye:
\t+@$(MAKE) -f Makefile \\
\t  -f tests/drivers/Makefile.drivers calistir_bagli dalga84-bagli; echo calistir_yalniz_adi
calistir_yanlis_dosya:
\t+@$(MAKE) -f Makefile calistir_dosyasiz
"""
SURUCU = """\
# Köke dahil edilmeyen bu satır yalnız birleşik okumada görünür, make test_tumu koşmaz.
test_tumu: calistir_tuzak
calistir_bagli: calistir_onkosul
\t+@$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _$@
_calistir_bagli: calistir_ic
\t@echo bagli
calistir_onkosul calistir_ic calistir_tuzak calistir_dosyasiz calistir_yalniz_adi calistir_yalin:
\t@echo $@
calistir_tarifsiz: calistir_yalin
.PHONY: dalga84-bagli dalga84-onkosul dalga123-kopuk+ek dalga84-tarifsiz
dalga84-bagli: dalga84-onkosul
dalga84-onkosul dalga123-kopuk+ek:
	@echo $@
dalga84-tarifsiz: calistir_bagli
dalga84-uzun: calistir_bagli
"""


def main():
    with tempfile.TemporaryDirectory() as td:
        kok = Path(td)
        (kok / SURUCU_MK).parent.mkdir(parents=True)
        (kok / "Makefile").write_text(KOK_MK, encoding="utf-8")
        (kok / SURUCU_MK).write_text(SURUCU, encoding="utf-8")
        bulunan = surucu_disarida(tarifleri_oku(kok), tarifleri_oku(kok, "Makefile", SURUCU_MK))
    beklenen = ["calistir_dosyasiz", "calistir_tarifsiz", "calistir_tuzak", "calistir_yalin", "calistir_yalniz_adi",
                "dalga123-kopuk+ek", "dalga84-tarifsiz"]
    if bulunan != beklenen:
        raise SystemExit(f"🔴 kayıt örnekleri: {bulunan}, beklenen {beklenen}")
    print("KAYIT ÖRNEKLERİ OK: şemsiye, iç çağrı ve önkoşul bağlı; tuzak, yanlış dosya, yalnız ad ve yalın kapı dışarıda")


if __name__ == "__main__":
    main()
