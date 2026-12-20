import java.io.*;
import java.security.*;
import java.security.spec.*;
import java.util.*;
import javax.crypto.*;

class Kahin {
    // Yalnız bilinen cevap deneyinde, tüketilen rastgeleliği de denetle.
    static class Akis extends SecureRandom {
        final byte[] veri;
        int i;
        Akis(byte[] v) { veri = v; }
        public void nextBytes(byte[] b) {
            System.arraycopy(veri, i, b, 0, b.length);
            i += b.length;
        }
        void bitti() {
            if (i != veri.length) throw new AssertionError(i);
        }
    }
    static boolean ters;
    static final DataInputStream gir = new DataInputStream(System.in);
    static void yaz(byte[]... list) throws IOException {
        for (byte[] b : list) System.out.write(b);
    }
    static byte[] son(byte[] a, int n) {
        return Arrays.copyOfRange(a, a.length-n, a.length);
    }

    static void kem(String ad, int k, int boy) throws Exception {
        var kg = KeyPairGenerator.getInstance(ad);
        var kem = KEM.getInstance(ad);
        for (int i=0; i<100; i++) {
            var u = new Akis(gir.readNBytes(64));
            kg.initialize(new NamedParameterSpec(ad), u);
            var a = kg.generateKeyPair();
            u.bitti();
            var m = new Akis(gir.readNBytes(32));
            var b = kem.newEncapsulator(a.getPublic(), m).encapsulate();
            m.bitti();
            var ac = kem.newDecapsulator(a.getPrivate());
            byte[] c = ters ? gir.readNBytes(boy) : b.encapsulation();
            if (c.length != boy || !Arrays.equals(c, b.encapsulation()) || !Arrays.equals(ac.decapsulate(c).getEncoded(), b.key().getEncoded()))
                throw new AssertionError("Kapsül");
            yaz(son(a.getPublic().getEncoded(),384*k+32),son(a.getPrivate().getEncoded(),64),
                c,b.key().getEncoded());
            c[i] ^= 1;
            yaz(ac.decapsulate(c).getEncoded());
        }
    }

    static void dsa(String ad, int k) throws Exception {
        var kg = KeyPairGenerator.getInstance(ad);
        for (int i=0; i<50; i++) {
            var u = new Akis(gir.readNBytes(32));
            kg.initialize(new NamedParameterSpec(ad), u);
            var a = kg.generateKeyPair();
            u.bitti();
            yaz(son(a.getPublic().getEncoded(),32+k*320),son(a.getPrivate().getEncoded(),32));
            for (int j=0; j<3; j++) {
                byte[] m = gir.readNBytes(gir.readUnsignedShort());
                var rnd = new Akis(gir.readNBytes(32));
                var s = Signature.getInstance(ad);
                s.initSign(a.getPrivate(),rnd);
                s.update(m);
                byte[] imza = s.sign();
                if (ters) {
                    var kemgu = gir.readNBytes(imza.length);
                    if (!Arrays.equals(imza, kemgu)) throw new AssertionError("İmza farklı");
                    imza = kemgu;
                }
                rnd.bitti();
                s.initVerify(a.getPublic());
                s.update(m);
                if (!s.verify(imza)) throw new AssertionError("İmza");
                yaz(imza);
            }
        }
    }

    public static void main(String[] a) throws Exception {
        ters = a[0].endsWith("-ters");
        switch (a[0].replace("-ters", "")) {
            case "keccak" -> {
                var sha = MessageDigest.getInstance("SHA3-256");
                for (int i=0; i<200; i++) yaz(sha.digest(gir.readNBytes(gir.readUnsignedShort())));
            }
            case "x25519" -> {
                var f = KeyFactory.getInstance("X25519");
                var p = NamedParameterSpec.X25519;
                for (int i=0; i<34; i++) {
                    var k = f.generatePrivate(new XECPrivateKeySpec(p,gir.readNBytes(32)));
                    var u = gir.readNBytes(32);
                    u[31] &= 127;
                    for (int j=0; j<16; j++) {
                        byte t=u[j]; u[j]=u[31-j]; u[31-j]=t;
                    }
                    var ka = KeyAgreement.getInstance("X25519");
                    ka.init(k);
                    ka.doPhase(f.generatePublic(new XECPublicKeySpec(p,new java.math.BigInteger(1,u))),true);
                    yaz(ka.generateSecret());
                }
            }
            case "kem" -> kem("ML-KEM-768", 3, 1088);
            case "dsa" -> dsa("ML-DSA-65", 6);
            case "dsa87" -> dsa("ML-DSA-87", 8);
            case "kem1024" -> kem("ML-KEM-1024", 4, 1568);
            default -> throw new IllegalArgumentException(a[0]);
        }
        if (gir.read() != -1) throw new AssertionError("Artık veri");
        System.out.flush();
    }
}
