package app.pulsedeck.control;

import java.io.ByteArrayOutputStream;
import java.math.BigInteger;
import java.security.*;
import java.security.spec.X509EncodedKeySpec;
import java.util.Arrays;
import java.util.Base64;

final class ReleaseCheck {
    static final String VERSION="2.6.2";
    static final String PUBLIC="MFkwEwYHKoZIzj0CAQYIKoZIzj0DAQcDQgAEkdAKKnDXpagaXsrjQ0j+5L6fD4GBYG58aBjhpg6sKHJ6Zo+xN8FUHoCSRSVYnS4uiIojR+YUJjRU8UWhbz1ILw==";
    static long number(String version){
        if(!version.matches("[0-9]{1,4}[.][0-9]{1,4}([.][0-9]{1,4})?"))throw new IllegalArgumentException();
        String[] parts=version.split("[.]");
        long n=0;
        for(int i=0;i<3;i++)n=n*10000+(i<parts.length?Integer.parseInt(parts[i]):0);
        return n;
    }
    static boolean signed(String payload,String signature)throws Exception{
        byte[] raw=Base64.getDecoder().decode(signature);
        if(raw.length!=64)return false;
        ByteArrayOutputStream values=new ByteArrayOutputStream();
        for(int i=0;i<64;i+=32){
            byte[] integer=new BigInteger(1,Arrays.copyOfRange(raw,i,i+32)).toByteArray();
            values.write(2);values.write(integer.length);values.write(integer);
        }
        ByteArrayOutputStream der=new ByteArrayOutputStream();
        der.write(48);der.write(values.size());values.writeTo(der);
        Signature verifier=Signature.getInstance("SHA256withECDSA");
        verifier.initVerify(KeyFactory.getInstance("EC").generatePublic(new X509EncodedKeySpec(Base64.getDecoder().decode(PUBLIC))));
        verifier.update(payload.getBytes("UTF-8"));
        return verifier.verify(der.toByteArray());
    }
    static boolean matches(byte[] bytes,String digest)throws Exception{
        if(bytes.length==0||!digest.matches("[0-9a-f]{64}"))return false;
        return new BigInteger(1,MessageDigest.getInstance("SHA-256").digest(bytes)).equals(new BigInteger(digest,16));
    }
}
