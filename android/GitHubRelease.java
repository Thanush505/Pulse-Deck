package app.pulsedeck.control;

import java.io.*;
import java.net.URL;
import javax.net.ssl.HttpsURLConnection;
import org.json.*;

final class GitHubRelease {
    static final class Result {
        final String version,notes,url,hash;
        Result(String version,String notes,String url,String hash){
            this.version=version;this.notes=notes;this.url=url;this.hash=hash;
        }
    }
    static final String REPO="Thanush505/Pulse-Deck";
    static final String API="https://api.github.com/repos/"+REPO+"/releases/latest";
    interface Progress {void update(int count,int total);}
    static byte[] get(String link,int limit)throws Exception{return get(link,limit,null);}
    static byte[] get(String link,int limit,Progress progress)throws Exception{
        URL url=new URL(link);
        for(int redirects=0;redirects<4;redirects++){
            if(!"https".equals(url.getProtocol())||!java.util.Arrays.asList("github.com","api.github.com","release-assets.githubusercontent.com","objects.githubusercontent.com","raw.githubusercontent.com").contains(url.getAuthority()))throw new IOException();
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
                        if(progress!=null)progress.update(bytes.size(),c.getContentLength());
                    }
                    return bytes.toByteArray();
                }
            }finally{c.disconnect();}
        }
        throw new IOException();
    }
    interface Read {byte[] read(String link,int max)throws Exception;}
    static Result latest(String installed,Read reader)throws Exception{
        byte[] raw=reader.read(API,512000);
        if(raw==null)return new Result("","No public stable release found.","","");
        JSONObject doc=new JSONObject(new String(raw,"UTF-8"));
        if(doc.getBoolean("draft")||doc.getBoolean("prerelease"))throw new IOException();
        String tag=doc.getString("tag_name"),v=tag.replaceFirst("^v","");
        String notes=doc.optString("body","");
        if(ReleaseCheck.number(v)<=ReleaseCheck.number(installed))return new Result(v,notes,"","");
        String base="PulseDeck-"+v,apk=base+".apk",exe=base+"-Setup.exe",manifest=base+"-release.json";
        JSONArray assets=doc.getJSONArray("assets");
        java.util.Set<String> names=new java.util.HashSet<>();
        for(int i=0;i<assets.length();i++){
            JSONObject a=assets.getJSONObject(i);
            if("uploaded".equals(a.optString("state")))names.add(a.getString("name"));
        }
        boolean attached=names.containsAll(java.util.Arrays.asList(apk,exe,manifest));
        String root=attached?"https://github.com/"+REPO+"/releases/download/"+tag+"/":
            "https://raw.githubusercontent.com/"+REPO+"/refs/heads/downloads/v"+v+"/";
        JSONObject envelope=new JSONObject(new String(reader.read(root+manifest,32000),"UTF-8"));
        String payload=envelope.getString("payload");
        if(!ReleaseCheck.signed(payload,envelope.getString("signature")))throw new IOException();
        JSONObject info=new JSONObject(payload),files=info.getJSONObject("files");
        if(!"Pulse Deck".equals(info.getString("product"))||!v.equals(info.getString("version"))
            ||!files.getString(exe).matches("[0-9a-f]{64}")||!files.getString(apk).matches("[0-9a-f]{64}"))throw new IOException();
        return new Result(v,notes,root+apk,files.getString(apk));
    }
}
