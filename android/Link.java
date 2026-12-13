package app.pulsedeck.control;

import java.io.*;
import java.net.*;
import java.security.*;
import java.security.cert.X509Certificate;
import java.security.cert.CertificateException;
import javax.net.ssl.*;
import org.json.*;

final class Link {
    static final String CABLE="https://127.0.0.1:8766";
    final String origin,hash;
    volatile String active,device;
    volatile boolean hybrid;
    volatile long latency;
    volatile long nextProbe=0;
    volatile boolean preferWifi;
    boolean secure(){return factory!=null;}
    String route(){return active.equals(CABLE)||!secure()?"USB":"Wi-Fi";}
    String saved(){return new JSONArray().put(origin).put("").put(hash).put(device).put(hybrid).toString();}
    private final String pin;
    private String token="";
    private SSLSocketFactory factory;

    Link(String code) throws Exception {
        JSONArray info=new JSONArray(code);
        origin=info.getString(0);
        pin=info.getString(1);
        hash=info.getString(2);
        active=origin;device=info.optString(3,"");hybrid=info.optBoolean(4,false);
        boolean stored=pin.isEmpty()&&device.matches("[0-9a-f]{64}")&&origin.startsWith("https://");
        if(!stored&&!pin.matches("[a-f0-9]{8}")) throw new IOException();
        if(origin.equals("http://127.0.0.1:8766")) return;
        if(!origin.matches("https://[0-9]{1,3}(\\.[0-9]{1,3}){3}:8766") ||
           !hash.matches("[a-fA-F0-9]{64}")) throw new IOException();
        byte[] expected=new byte[32];
        for(int i=0;i<32;i++)expected[i]=(byte)Integer.parseInt(hash.substring(2*i,2*i+2),16);
        SSLContext tls=SSLContext.getInstance("TLS");
        tls.init(null,new TrustManager[]{new X509TrustManager(){
            public X509Certificate[] getAcceptedIssuers(){return new X509Certificate[0];}
            public void checkClientTrusted(X509Certificate[] chain,String auth)throws CertificateException{throw new CertificateException();}
            public void checkServerTrusted(X509Certificate[] chain,String auth)throws CertificateException{
                try {
                    if(chain==null||chain.length==0)throw new CertificateException();
                    chain[0].checkValidity();
                    byte[] digest=MessageDigest.getInstance("SHA-256").digest(chain[0].getEncoded());
                    if(!MessageDigest.isEqual(expected,digest))throw new CertificateException();
                }catch(GeneralSecurityException error){throw new CertificateException(error);}
            }
        }},null);
        factory=tls.getSocketFactory();
    }
    private int revision=-1;
    synchronized JSONObject dashboard(String path,String body,int known)throws Exception{
        revision=known;
        try{return send(path,body);}finally{revision=-1;}
    }
    boolean paired(){return !token.isEmpty();}
    synchronized String remember()throws Exception{
        if(!secure()||!paired())throw new IOException();
        device=exchange(active,"/remember",Identity.registration().toString()).getString("id");
        return device;
    }
    private void resume()throws Exception{
        JSONObject data=new JSONObject().put("id",device);
        String nonce=exchange(active,"/challenge",data.toString()).getString("nonce");
        data.put("nonce",nonce).put("proof",Identity.proof(nonce));
        token=exchange(active,"/resume",data.toString()).getString("token");
    }
    synchronized JSONObject send(String path,String body)throws Exception{
        boolean safe=DeckMath.readOnly(path,body);
        if(token.isEmpty()){
            if(pin.isEmpty()){
                active=origin;
                try{resume();}
                catch(IOException e){
                    if(!hybrid||!secure()||e.getMessage()!=null&&e.getMessage().startsWith("PC response"))throw e;
                    active=CABLE;resume();
                }
            }else token=exchange(origin,"/pair",pin).getString("token");
        }
        long now=android.os.SystemClock.elapsedRealtime();
        if(secure()&&!origin.equals(CABLE)&&DeckMath.probe(safe,hybrid,preferWifi,active.equals(CABLE),now,nextProbe)){
            String preferred=preferWifi?origin:CABLE;
            nextProbe=now+(preferWifi?15000:6000);
            try{exchange(preferred,"/ping","state");active=preferred;}catch(Exception ignored){}
        }
        long start=android.os.SystemClock.elapsedRealtime();
        JSONObject response;
        try{response=exchange(active,path,body);}
        catch(IOException e){
            if(!safe)throw e;
            if("PC response 401".equals(e.getMessage())&&!device.isEmpty()){
                resume();
                response=exchange(active,path,body);
            }else if(hybrid&&secure()&&!(e.getMessage()!=null&&e.getMessage().startsWith("PC response"))){
                String other=active.equals(origin)?CABLE:origin;
                response=exchange(other,path,body);active=other;
                nextProbe=android.os.SystemClock.elapsedRealtime()+10000;
            }else throw e;
        }
        if(response.has("hybrid"))hybrid=response.optBoolean("hybrid");
        latency=android.os.SystemClock.elapsedRealtime()-start;
        return response;
    }
    private JSONObject exchange(String endpoint,String path,String body)throws Exception{
        HttpURLConnection c=(HttpURLConnection)new URL(endpoint+path).openConnection(Proxy.NO_PROXY);
        try{
            if(factory!=null)((HttpsURLConnection)c).setSSLSocketFactory(factory);
            c.setInstanceFollowRedirects(false);
            boolean probe=path.equals("/ping")&&(endpoint.equals(CABLE)||!endpoint.equals(active));
            boolean dashboard=hybrid&&DeckMath.readOnly(path,body);
            c.setReadTimeout(probe?1200:6500);c.setConnectTimeout(probe?500:dashboard?1450:3200);
            c.setRequestMethod("POST");c.setDoOutput(true);
            c.setRequestProperty("Origin",endpoint);
            if(revision>=0)c.setRequestProperty("X-Pulse-Revision",String.valueOf(revision));
            if(!body.equals("state"))c.setRequestProperty("X-Pulse-Command",java.util.UUID.randomUUID().toString());
            c.setRequestProperty("X-Deck","1");
            if(!token.isEmpty())c.setRequestProperty("Authorization",token);
            byte[] raw=body.getBytes("UTF-8");
            c.setFixedLengthStreamingMode(raw.length);
            try(OutputStream out=c.getOutputStream()){out.write(raw);}
            if(c.getResponseCode()!=200)throw new IOException("PC response "+c.getResponseCode());
            try(InputStream input=c.getInputStream()){
                ByteArrayOutputStream bytes=new ByteArrayOutputStream();
                byte[] buf=new byte[4096];
                for(int n;(n=input.read(buf))!=-1;){
                    if(bytes.size()>5100000)throw new IOException();
                    bytes.write(buf,0,n);
                }
                return new JSONObject(bytes.toString("UTF-8"));
            }
        }finally{c.disconnect();}
    }
}
