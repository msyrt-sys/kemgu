"""x86 UART denetimi yardımcıya taşınan port erişimini izler, sahte yolları reddeder."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "test"))
from x86_uart_yolu import yol_bul

PORT = "movl 0x10(%rip), %edi # 0x9000 <kem_uart_port>"
PCI = "movq 0x10(%rip), %rcx # 0x9010 <kem_uart_pci_port>"
YAZ = ["inb %dx, %al", "testb $0x20, %al", "jne {son}", "pause", "son:movl %esi, %eax", "outb %al, %dx", "retq"]
KARALAMA = [PORT, "inb %dx, %al", "movb $0x5a, %al", "outb %al, %dx", "inb %dx, %al"]


def dokum(**islevler):
    """Her komuta bir adres ver. Çağrı `@ad`, işlev içi dal `{etiket}` ile yazılır."""
    adres, bas, satirlar = 0x1000, {}, []
    for ad, komutlar in islevler.items():
        bas[ad] = adres
        etiket = {k.split(":")[0]: adres+i for i, k in enumerate(komutlar) if ":" in k and "#" not in k}
        satirlar.append((adres, ad, None, None))
        for k in komutlar:
            if ":" in k and "#" not in k:
                k = k.split(":", 1)[1]
            satirlar.append((adres, ad, k, etiket))
            adres += 1
        adres += 16
    metin = []
    for a, ad, k, etiket in satirlar:
        if k is None:
            metin.append(f"{a:016x} <{ad}>:")
            continue
        for e, h in etiket.items():
            k = k.replace("{"+e+"}", f"0x{h:x} <{ad}+0x{h-bas[ad]:x}>")
        for d, h in bas.items():
            k = k.replace("@"+d, f"0x{h:x} <{d}>")
        metin.append(f"  {a:x}:      \t{k}")
    return "\n".join(metin)


class UartYolu(unittest.TestCase):
    def bul(self, *, disarida=(), **islevler):
        sonuc = yol_bul(dokum(**islevler), set(islevler)-set(disarida))
        return sonuc and sonuc[0]

    def test_gomulu(self):
        self.assertEqual(self.bul(kem_uart_bayt=[*KARALAMA, PORT, *YAZ]), ("kem_uart_bayt",))

    def test_yardimci(self):
        self.assertEqual(self.bul(kem_uart_bayt=[PORT, "callq @yaz", PCI, "retq"], yaz=YAZ),
                         ("kem_uart_bayt", "yaz"))
        # Son çağrı dal komutuna, port erişimi yaprak işlevlere dönüşebilir.
        self.assertTrue(self.bul(
            kem_uart_bayt=[PORT, "jmp @yaz"],
            yaz=["callq @oku", "andl $0x20, %eax", "je {son}", "son:jmp @kapi"],
            oku=["inb %dx, %al", "retq"], kapi=["outb %al, %dx", "retq"]))

    def test_sahte_yollar(self):
        yok = {
            "yalnız karalama": dict(kem_uart_bayt=[*KARALAMA, "outb %al, %dx", "retq"]),
            "çağrılmayan yardımcı": dict(kem_uart_bayt=[*KARALAMA, PORT, "retq"], yaz=YAZ),
            "THRE sınanmıyor": dict(kem_uart_bayt=[PORT, "callq @yaz", "retq"],
                                    yaz=["inb %dx, %al", "outb %al, %dx", "retq"]),
            "yalnız ikinci UART": dict(kem_uart_bayt=[*KARALAMA, PCI, *YAZ]),
            "C sürücüsü": dict(kem_uart_bayt=[PORT, "callq @c_yaz", "retq"], c_yaz=YAZ, disarida=("c_yaz",)),
            "dönmeyen panik": dict(kem_uart_bayt=[PORT, "je {son}", "callq @panik", "son:retq"],
                                   panik=[*YAZ[:-1], "hlt"]),
        }
        for ad, islevler in yok.items():
            with self.subTest(ad):
                self.assertIsNone(self.bul(**islevler))


if __name__ == "__main__":
    unittest.main()
