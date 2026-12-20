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
    static final DataInputStream gir = new DataInputStream(System.in);
    static void yaz(byte[]... list) throws IOException {
        for (byte[] b : list) System.out.write(b);
    }
    public static void main(String[] a) throws Exception {
        switch (a[0]) {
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
            default -> throw new IllegalArgumentException(a[0]);
        }
        if (gir.read() != -1) throw new AssertionError("Artık veri");
        System.out.flush();
    }
}
