package app.pulsedeck.control;

import android.app.*;
import android.content.*;
import android.net.Uri;
import android.widget.*;
import java.io.*;
import java.net.URL;
import java.util.concurrent.*;
import javax.net.ssl.HttpsURLConnection;
import org.json.*;

final class Updates {
    static final String REPO="Thanush505/Pulse-Deck";
    static final String API="https://api.github.com/repos/"+REPO+"/releases/latest";
    final Main h;
    final ExecutorService network=Executors.newSingleThreadExecutor();
    String version="",url="",hash="",notified="";
    boolean busy;
    long last=-1;
    final Runnable timer=new Runnable(){public void run(){
        if(!h.visible)return;
        check(false);h.ui.postDelayed(this,600000);
    }};
    Updates(Main host){h=host;}
    void start(){h.ui.removeCallbacks(timer);h.ui.post(timer);}
    void pause(){h.ui.removeCallbacks(timer);}
    void close(){pause();network.shutdownNow();}
    static byte[] get(String link,int limit)throws Exception{
        URL url=new URL(link);
        for(int redirects=0;redirects<4;redirects++){
            if(!"https".equals(url.getProtocol())||!java.util.Arrays.asList("github.com","api.github.com","release-assets.githubusercontent.com","objects.githubusercontent.com").contains(url.getAuthority()))throw new IOException();
            HttpsURLConnection c=(HttpsURLConnection)url.openConnection();
            try{
                c.setInstanceFollowRedirects(false);c.setConnectTimeout(10000);c.setReadTimeout(15000);
                c.setRequestProperty("User-Agent","PulseDeck/"+ReleaseCheck.VERSION);
                int code=c.getResponseCode();
                if(code==404&&link.equals(API))return null;
                if(code==301||code==302||code==303||code==307||code==308){
                    url=new URL(url,c.getHeaderField("Location"));continue;
                }
                if(code!=200)throw new IOException();
                try(InputStream in=c.getInputStream()){
                    ByteArrayOutputStream bytes=new ByteArrayOutputStream();
                    byte[] buf=new byte[16384];
                    for(int n;(n=in.read(buf))!=-1;){
                        if(bytes.size()+n>limit||Thread.currentThread().isInterrupted())throw new IOException();
                        bytes.write(buf,0,n);
                    }
                    return bytes.toByteArray();
                }
            }finally{c.disconnect();}
        }
        throw new IOException();
    }
    static String[] latest()throws Exception{
        byte[] raw=get(API,512000);
        if(raw==null)return new String[]{"No public stable release found."};
        JSONObject doc=new JSONObject(new String(raw,"UTF-8"));
        if(doc.getBoolean("draft")||doc.getBoolean("prerelease"))throw new IOException();
        String tag=doc.getString("tag_name"),v=tag.replaceFirst("^v","");
        if(ReleaseCheck.number(v)<=ReleaseCheck.number(ReleaseCheck.VERSION))return new String[]{"No newer stable version."};
        String base="PulseDeck-"+v,apk=base+".apk",exe=base+"-Setup.exe",manifest=base+"-release.json";
        JSONArray assets=doc.getJSONArray("assets");
        java.util.Set<String> names=new java.util.HashSet<>();
        for(int i=0;i<assets.length();i++){
            JSONObject a=assets.getJSONObject(i);
            if("uploaded".equals(a.optString("state")))names.add(a.getString("name"));
        }
        if(!names.containsAll(java.util.Arrays.asList(apk,exe,manifest)))throw new IOException();
        String root="https://github.com/"+REPO+"/releases/download/"+tag+"/";
        JSONObject envelope=new JSONObject(new String(get(root+manifest,32000),"UTF-8"));
        String payload=envelope.getString("payload");
        if(!ReleaseCheck.signed(payload,envelope.getString("signature")))throw new IOException();
        JSONObject info=new JSONObject(payload),files=info.getJSONObject("files");
        if(!"Pulse Deck".equals(info.getString("product"))||!v.equals(info.getString("version"))
            ||!files.getString(exe).matches("[0-9a-f]{64}")||!files.getString(apk).matches("[0-9a-f]{64}"))throw new IOException();
        return new String[]{v,root+apk,files.getString(apk)};
    }
    void check(boolean manual){
        long now=android.os.SystemClock.elapsedRealtime();
        if(busy){if(manual)Share.note(h,"Update check or download in progress");return;}
        if(!manual&&last>=0&&now-last<21600000L){
            if(!version.isEmpty()&&!version.equals(notified))offer();
            return;
        }
        busy=true;last=now;
        if(manual)Share.note(h,"Checking GitHub for updates…");
        network.execute(()->{
            try{
                String[] result=latest();
                h.ui.post(()->{
                    busy=false;version="";
                    if(result.length==1){if(manual&&h.visible)Share.note(h,result[0]);return;}
                    version=result[0];url=result[1];hash=result[2];
                    if(manual||!notified.equals(version))offer();
                });
            }catch(Exception e){h.ui.post(()->{busy=false;version="";if(manual&&h.visible)Share.note(h,"GitHub unavailable or release verification failed. Try again later.");});}
        });
    }
    void offer(){
        if(!h.visible||h.isFinishing()||h.isDestroyed()||h.scanning)return;
        notified=version;
        String v=version,link=url,digest=hash;
        new AlertDialog.Builder(h).setTitle("Pulse Deck "+v+" available")
            .setMessage("Installed "+ReleaseCheck.VERSION+". Save the verified APK, then open it from Files to approve the update. Update your PC to "+v+" in Studio → Check release.")
            .setNegativeButton("Later",null).setPositiveButton("Save APK",(d,w)->{
                if(busy)return;
                busy=true;url=link;hash=digest;
                Intent choose=new Intent(Intent.ACTION_CREATE_DOCUMENT).addCategory(Intent.CATEGORY_OPENABLE)
                    .setType("application/vnd.android.package-archive").putExtra(Intent.EXTRA_TITLE,"PulseDeck-"+v+".apk");
                try{h.startActivityForResult(choose,74);}catch(ActivityNotFoundException e){busy=false;Share.note(h,"No document picker available.");}
            }).show();
    }
    void save(Uri uri){
        if(!busy||uri==null||!"content".equals(uri.getScheme())||version.isEmpty()){busy=false;return;}
        Share.note(h,"Downloading and verifying APK…");
        network.execute(()->{
            boolean ok=false;
            try{
                byte[] apk=get(url,32000000);
                if(!ReleaseCheck.matches(apk,hash))throw new IOException();
                try(OutputStream out=h.getContentResolver().openOutputStream(uri,"wt")){out.write(apk);}
                ok=true;
            }catch(Exception ignored){}
            String message=ok?"Verified APK saved. Open it in Files to update.":"Update failed. Ignore the incomplete file and try again.";
            h.ui.post(()->{busy=false;if(!h.isDestroyed())Share.note(h,message);});
        });
    }
}
