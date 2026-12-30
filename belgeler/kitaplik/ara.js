// JavaScript kapalıyken de bütün adlar ve bağlantılar okunabilir.
const alan = document.querySelector("input");
const satirlar = [...document.querySelectorAll("li")];
const kucult = s => s.toLowerCase().replaceAll("ı", "i").replaceAll("\u0307", "");
function daralt() {
    const aranan = kucult(alan.value.trim()).split(/\s+/);
    let sayi = 0;
    for (const satir of satirlar) {
        const metin = kucult(satir.textContent);
        satir.hidden = !aranan.every(s => metin.includes(s));
        if (!satir.hidden) sayi++;
    }
    document.querySelector("output").textContent = sayi + " eşleşme";
}
alan.form.hidden = false;
alan.addEventListener("input", daralt);
alan.form.addEventListener("submit", e => e.preventDefault());
window.addEventListener("pageshow", daralt);
