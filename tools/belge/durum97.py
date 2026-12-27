"""Arşiv dışındaki Markdown başvurularının kontrol kapsamını yaz."""
from pathlib import Path
import sys

TARIHI = set("""
BADGES KIRMIZI_QUEUE NOTES_TRACK_B PROGRESS D3_Selfhost_Parite_Denetimi
F4.2b_Direktif KEMGU_Direktif_Ek_v1.1 KEMGU_Mekanize_Onarim_Plan
KEMGU_DRF_Genisletme_Plan KEMGU-novelty-pozisyon TaggedUnion_Codegen_Direktif
KEMGU_Dalga26_Karisik_Yuk Kanal_Omru_Arastirma_Notu
""".split())

OLCUM = {
    "README.md": "İlk program ve derleme komutları, calistir_kurulum",
    "belgeler/KURULUM.md": "CI ve yerel paket kümeleri, calistir_kurulum",
    "belgeler/BASLAMAK.md": "Tek kurulum bağlantısı, calistir_kurulum",
    "belgeler/KEMGU_Kurulum.md": "Seri konsol komutları, calistir_kurulum_qemu",
    "belgeler/kurulum/README.md": "Temiz klonda konak ve LSP, calistir_kurulum",
    "belgeler/kurulum/qemu.md": "İki QEMU komutu ve konuk yanıtları, calistir_kurulum",
    "belgeler/kurulum/telefon.md": "QEMU komutları ARM64 Linux'ta, calistir_telefon, telefonda sınanmadı",
    "belgeler/Surum_Notlari_1.0.md": "Maddelerde kapı ve sınırlarda bulgu bağı",
    "belgeler/KEMGU_OS_Ag.md": "Sanal Ethernet ve yerel HTTP, fiziksel aygıtlar sınanmadı",
    "belgeler/KEMGU_OS_Kullanici_Kilavuzu.md": "Komut, seçenek ve örnek oturumlar, ayrıntı iddialar.tsv",
    "belgeler/KEMGU_OS_Program_Yazma.md": "Konuk örnekleri, calistir_bm_x86_belge15",
    "belgeler/KEMGU_OS_Klavye_Duzeni.md": "PS/2, USB ve seri, calistir_bm_x86_klavye16",
    "belgeler/KEMGU_OS_USB_Olaylari.md": "QEMU topolojileri, calistir_x86_usb_matris",
    "belgeler/KEMGU_OS_Syscall_ABI.md": "Çekirdek ve açıklama sözlükleri, calistir_belge_baglari",
}


def kapsam(p):
    if p.as_posix() in OLCUM:
        return OLCUM[p.as_posix()]
    if p.parent == Path("belgeler/kitap") and p.stem[:2].isdigit():
        return "Etiketli kod blokları, calistir_kitap"
    if p.parent == Path("belgeler/stdlib") and p.stem in {
            "matematik", "karsilastir", "sayisal", "metin", "dizi", "opsiyonel", "dosya"}:
        return "Seçili örnek çıktıları, calistir_kitap"
    return "Yalnız yerel başvurular, içerik ayrıca sınanmadı"


def rapor(yollar):
    yield "belge\tdurum\tdoğrulama kapsamı (tümünde calistir_belge_baglari)\n"
    for p in sorted(yollar):
        if p.is_relative_to("belgeler/arsiv"):
            continue
        durum = "tarihî" if p.stem in TARIHI else "güncel"
        yield f"{p.as_posix()}\t{durum}\t{kapsam(p)}\n"


if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "kapi"))
    from belge_baglari import dosyalar
    sys.stdout.writelines(rapor(dosyalar()))
