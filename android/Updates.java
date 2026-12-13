package app.pulsedeck.control;

import android.app.*;
import android.content.*;
import android.net.Uri;
import android.widget.*;
import java.io.*;
import java.util.concurrent.*;

final class Updates {
    final Main h;
    final ExecutorService network=Executors.newSingleThreadExecutor();
    String version="",url="",hash="",notified="";
    String notes="";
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
                GitHubRelease.Result result=GitHubRelease.latest(ReleaseCheck.VERSION,GitHubRelease::get);
                h.ui.post(()->{
                    busy=false;version="";
                    if(result.url.isEmpty()){
                        if(manual&&h.visible&&!h.isDestroyed())new AlertDialog.Builder(h).setTitle("Check for Updates")
                            .setMessage("Installed "+ReleaseCheck.VERSION+"   ·   Latest "+(result.version.isEmpty()?"unknown":result.version)+
                                (result.version.isEmpty()?"":"\nNo newer stable release.")+"\n\n"+result.notes)
                            .setPositiveButton("Done",null).show();
                        return;
                    }
                    version=result.version;url=result.url;hash=result.hash;notes=result.notes;
                    if(manual||!notified.equals(version))offer();
                });
            }catch(Exception e){h.ui.post(()->{busy=false;last=-1;version="";if(manual)retry("GitHub unavailable or the release could not be verified.");});}
        });
    }
    void retry(String message){
        if(h.visible&&!h.isDestroyed()&&!h.isFinishing())
            new AlertDialog.Builder(h).setTitle("Update interrupted").setMessage(message)
                .setPositiveButton("Retry",(d,w)->check(true)).setNegativeButton("Later",null).show();
    }
    void offer(){
        if(!h.visible||h.isFinishing()||h.isDestroyed()||h.scanning)return;
        notified=version;
        String v=version,link=url,digest=hash;
        new AlertDialog.Builder(h).setTitle("Pulse Deck "+v+" available")
            .setMessage("Installed "+ReleaseCheck.VERSION+". Save the verified APK, then open it from Files to approve the update. Update your PC to "+v+" in Studio → Check for Updates.\n\nRelease notes\n"+notes)
            .setNegativeButton("Later",null).setPositiveButton("Update Now",(d,w)->{
                if(busy)return;
                busy=true;version=v;url=link;hash=digest;
                Intent choose=new Intent(Intent.ACTION_CREATE_DOCUMENT).addCategory(Intent.CATEGORY_OPENABLE)
                    .setType("application/vnd.android.package-archive").putExtra(Intent.EXTRA_TITLE,"PulseDeck-"+v+".apk");
                try{h.startActivityForResult(choose,74);}catch(ActivityNotFoundException e){busy=false;Share.note(h,"No document picker available.");}
            }).show();
    }
    void save(Uri uri){
        if(!busy||uri==null||!"content".equals(uri.getScheme())||version.isEmpty()){busy=false;return;}
        ProgressBar bar=new ProgressBar(h,null,android.R.attr.progressBarStyleHorizontal);
        bar.setIndeterminate(true);
        AlertDialog progress=new AlertDialog.Builder(h).setTitle("Downloading and verifying APK")
            .setView(bar).setCancelable(false).show();
        network.execute(()->{
            boolean ok=false;
            try{
                byte[] apk=GitHubRelease.get(url,32000000,(count,total)->h.ui.post(()->{
                    if(total>0){bar.setIndeterminate(false);bar.setMax(total);bar.setProgress(count);}
                    progress.setTitle("Downloading · "+count/1024+" KB");
                }));
                if(!ReleaseCheck.matches(apk,hash))throw new IOException();
                try(OutputStream out=h.getContentResolver().openOutputStream(uri,"wt")){out.write(apk);}
                ok=true;
            }catch(Exception ignored){}
            String message=ok?"Verified APK saved. Open it in Files to update.":"Update failed. Ignore the incomplete file and try again.";
            boolean success=ok;
            h.ui.post(()->{
                busy=false;if(h.isDestroyed())return;
                progress.dismiss();
                if(success)Share.note(h,message);else retry(message);
            });
        });
    }
}
