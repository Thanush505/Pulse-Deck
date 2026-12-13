package app.pulsedeck.control;

import android.content.*;
import android.os.Build;
import android.security.keystore.*;
import android.util.Base64;
import java.security.*;
import java.security.spec.ECGenParameterSpec;
import org.json.*;

final class Identity {
    private static final String ALIAS="pulse-device-v8";
    private static KeyStore store() throws Exception {
        KeyStore keys=KeyStore.getInstance("AndroidKeyStore");
        keys.load(null);return keys;
    }
    static JSONObject registration() throws Exception {
        if(!store().containsAlias(ALIAS)){
            KeyPairGenerator g=KeyPairGenerator.getInstance("EC","AndroidKeyStore");
            g.initialize(new KeyGenParameterSpec.Builder(ALIAS,KeyProperties.PURPOSE_SIGN)
                .setAlgorithmParameterSpec(new ECGenParameterSpec("secp256r1"))
                .setDigests(KeyProperties.DIGEST_SHA256).build());
            g.generateKeyPair();
        }
        byte[] pub=store().getCertificate(ALIAS).getPublicKey().getEncoded();
        return new JSONObject().put("name",Build.MODEL).put("key",Base64.encodeToString(pub,Base64.NO_WRAP));
    }
    static String proof(String nonce)throws Exception{
        if(!nonce.matches("PulseDeck/v8/[a-zA-Z0-9_-]{43}"))throw new GeneralSecurityException();
        Signature signature=Signature.getInstance("SHA256withECDSA");
        signature.initSign((PrivateKey)store().getKey(ALIAS,null));
        signature.update(nonce.getBytes("UTF-8"));
        return Base64.encodeToString(signature.sign(),Base64.NO_WRAP);
    }
    static SharedPreferences prefs(Context c){return c.getSharedPreferences("pulse8",Context.MODE_PRIVATE);}
    static void forget(Context c){
        prefs(c).edit().remove("computer").apply();
        try{store().deleteEntry(ALIAS);}catch(Exception ignored){}
    }
}
