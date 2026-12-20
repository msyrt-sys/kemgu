// JDK 25, TLS 1.3. Yalnız yerel deney için iki ayrı uç.
// Eşin açık sertifikası önceden doğrulanmış olmalıdır.
import java.io.*;
import java.net.*;
import java.nio.ByteBuffer;
import java.nio.file.*;
import java.nio.file.attribute.PosixFilePermissions;
import java.security.*;
import java.security.cert.CertificateFactory;
import java.util.*;
import javax.net.ssl.*;

class Hibrit {
    static SSLContext baglam(Path kimlik, Path es) throws Exception {
        char[] parola = System.console() != null
            ? System.console().readPassword("Deney anahtarlığı parolası > ")
            : new BufferedReader(new InputStreamReader(System.in)).readLine().toCharArray();
        var km = KeyManagerFactory.getInstance(KeyManagerFactory.getDefaultAlgorithm());
        try {
            var ks = KeyStore.getInstance("PKCS12");
            try (var f = Files.newInputStream(kimlik)) {
                ks.load(f, parola);
            }
            km.init(ks, parola);
        } finally {
            Arrays.fill(parola, '\0');
        }
        var guven = KeyStore.getInstance("PKCS12");
        guven.load(null, null);
        try (var f = Files.newInputStream(es)) {
            var sertifika = CertificateFactory.getInstance("X.509").generateCertificate(f);
            guven.setCertificateEntry("es", sertifika);
        }
        var tm = TrustManagerFactory.getInstance(TrustManagerFactory.getDefaultAlgorithm());
        tm.init(guven);
        var ctx = SSLContext.getInstance("TLSv1.3");
        ctx.init(km.getKeyManagers(), tm.getTrustManagers(), null);
        return ctx;
    }

    static void kur(SSLSocket s, boolean sunucu, Path hedef) throws Exception {
        s.setSoTimeout(12000);
        var p = s.getSSLParameters();
        p.setProtocols(new String[] {"TLSv1.3"});
        p.setNamedGroups(new String[] {"X25519MLKEM768"});
        p.setNeedClientAuth(true);
        s.setSSLParameters(p);
        s.startHandshake();
        var oturum = (ExtendedSSLSession) s.getSession();
        oturum.getPeerPrincipal();
        // Sunucu istemciyi de doğrulamadan istemcinin dosya yazmasını önle.
        if (sunucu) {
            s.getOutputStream().write(1);
            s.getOutputStream().flush();
        } else if (s.getInputStream().read() != 1) {
            throw new SSLException("Karşı uç onayı yok");
        }
        byte[] veri = oturum.exportKeyingMaterialData("EXPORTER-KEMGU-Gizli-Hat-v1", new byte[0], 48);
        var izin = PosixFilePermissions.asFileAttribute(PosixFilePermissions.fromString("rw-------"));
        var kip = Set.of(StandardOpenOption.CREATE_NEW, StandardOpenOption.WRITE, StandardOpenOption.SYNC);
        try (var f = Files.newByteChannel(hedef, kip, izin)) {
            var b = ByteBuffer.wrap(veri);
            while (b.hasRemaining()) f.write(b);
        } finally {
            Arrays.fill(veri, (byte)0);
        }
    }

    static byte[] son(byte[] a, int n) {
        return Arrays.copyOfRange(a,a.length-n,a.length);
    }

    static byte[] kat(byte[]... d) {
        var b = new ByteArrayOutputStream();
        for (var x : d) b.writeBytes(x);
        return b.toByteArray();
    }

    static byte[] oku(int n) throws IOException {
        var b = System.in.readNBytes(n);
        if (b.length != n) throw new EOFException();
        return b;
    }

    static byte[] sha(byte[]... d) throws Exception {
        return MessageDigest.getInstance("SHA-256").digest(kat(d));
    }

    static byte[] mac(byte[] k, byte[]... b) throws Exception {
        var h = javax.crypto.Mac.getInstance("HmacSHA256");
        h.init(new javax.crypto.spec.SecretKeySpec(k, "HmacSHA256"));
        return h.doFinal(kat(b));
    }

    static byte[] bayt(String s) {
        return s.getBytes(java.nio.charset.StandardCharsets.US_ASCII);
    }

    static PublicKey acik(String ad, byte[] b) throws Exception {
        // Sağlayıcının X.509 SubjectPublicKeyInfo başlığını koru.
        var kod = KeyPairGenerator.getInstance(ad).generateKeyPair().getPublic().getEncoded();
        System.arraycopy(b,0,kod,kod.length-b.length,b.length);
        return KeyFactory.getInstance(ad).generatePublic(new java.security.spec.X509EncodedKeySpec(kod));
    }

    // Yalnız yerel birlikte çalışma deneyi. Standart girdi/çıktı üzerinden
    // karşı uç kimliği, selamlar ve kanıtlar taşınır. Trafik kökü dışa çıkmaz.
    static void hibrit() throws Exception {
        var kimlik = KeyPairGenerator.getInstance("ML-DSA-65").generateKeyPair();
        var pk = son(kimlik.getPublic().getEncoded(),1952);
        System.out.write(pk);
        System.out.flush();
        var es = oku(1952);
        var ilk = oku(1253);
        var on = kat(bayt("KGH1"),new byte[]{0},sha(es));
        if (!Arrays.equals(on,Arrays.copyOf(ilk,37))) throw new SignatureException();
        var kem = javax.crypto.KEM.getInstance("ML-KEM-768").newEncapsulator(
            acik("ML-KEM-768",Arrays.copyOfRange(ilk,37,1221))).encapsulate();
        var x = KeyPairGenerator.getInstance("X25519").generateKeyPair();
        var ka = javax.crypto.KeyAgreement.getInstance("X25519");
        ka.init(x.getPrivate());
        ka.doPhase(acik("X25519",son(ilk,32)),true);
        var cevap = kat(bayt("KGH1"),new byte[]{1},sha(pk),kem.encapsulation(),son(x.getPublic().getEncoded(),32));
        var t = sha(ilk,cevap);
        var prk = mac(t,kem.key().getEncoded(),ka.generateSecret());
        var bilgi = kat(bayt("KGH1-X25519MLKEM768"),t);
        var kok = mac(prk,bilgi,new byte[]{1});
        var sol = mac(prk,kok,bilgi,new byte[]{2});
        var sag = mac(prk,sol,bilgi,new byte[]{3});
        var s = Signature.getInstance("ML-DSA-65");
        s.initSign(kimlik.getPrivate());
        s.update(kat(bayt("KGH1-SIG"),new byte[]{1},t));
        System.out.write(kat(cevap,s.sign(),sag));
        System.out.flush();
        s.initVerify(acik("ML-DSA-65",es));
        s.update(kat(bayt("KGH1-SIG"),new byte[]{0},t));
        if (!s.verify(oku(3309)) || !MessageDigest.isEqual(sol,oku(32)))
            throw new SignatureException("Hibrit onay");
        System.out.write(sha(kok));
        System.out.flush();
        Arrays.fill(kok,(byte)0);
    }

    public static void main(String[] a) throws Exception {
        if (Arrays.equals(a,new String[]{"--kip","hibrit"})) {
            hibrit();
            return;
        }
        if (Arrays.equals(a,new String[]{"ornek-kimlik"})) {
            // Yalnız geçici QEMU imajına yönlendirilen test tohumu ve açık anahtar.
            if (System.console() != null) throw new IllegalArgumentException("Deney borusu gerekli");
            var kp = KeyPairGenerator.getInstance("ML-DSA-65").generateKeyPair();
            System.out.write(kat(son(kp.getPrivate().getEncoded(),32),son(kp.getPublic().getEncoded(),1952)));
            System.out.flush();
            return;
        }
        if (a.length != 5 || !(a[0].equals("dinle") || a[0].equals("baglan")))
            throw new IllegalArgumentException("dinle|baglan PORT kimlik.p12 es.cer hat.psk");
        var ctx = baglam(Path.of(a[2]), Path.of(a[3]));
        var adres = InetAddress.getByName("127.0.0.1");
        int port = Integer.parseInt(a[1]);
        var dosya = Path.of(a[4]);
        if (a[0].equals("dinle")) {
            try (var l = ctx.getServerSocketFactory().createServerSocket(port, 1, adres)) {
                l.setSoTimeout(20000);
                System.out.println("DINLIYOR " + l.getLocalPort());
                try (var s = (SSLSocket) l.accept()) {
                    kur(s, true, dosya);
                }
            }
        } else {
            try (var s = (SSLSocket) ctx.getSocketFactory().createSocket(adres, port)) {
                kur(s, false, dosya);
            }
        }
    }
}
