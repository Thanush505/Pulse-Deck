package app.pulsedeck.control;
import android.media.*;
import android.widget.*;
import java.io.*;

final class Sounds {
    private ToneGenerator player;
    private SoundPool pool;
    private int sound;
    void importClip(Main h,android.net.Uri uri){
        if(!"content".equals(uri.getScheme()))return;
        h.worker.execute(()->{
            File tmp=new File(h.getFilesDir(),"click.tmp");
            try{
                try(InputStream in=h.getContentResolver().openInputStream(uri);OutputStream out=new FileOutputStream(tmp)){
                    byte[] buf=new byte[8192];int count,total=0;
                    while((count=in.read(buf))!=-1){
                        total+=count;if(total>524288)throw new IOException();
                        out.write(buf,0,count);
                    }
                }
                if(!tmp.renameTo(new File(h.getFilesDir(),"click.audio")))throw new IOException();
                h.ui.post(()->{if(!h.isDestroyed())load(h,true);});
            }catch(Exception e){
                tmp.delete();
                h.ui.post(()->Toast.makeText(h,"Choose a short sound under 512 KB",Toast.LENGTH_LONG).show());
            }
        });
    }
    void load(Main h,boolean preview){
        File f=new File(h.getFilesDir(),"click.audio");
        if(!f.exists())return;
        release();
        try{
            pool=new SoundPool.Builder().setMaxStreams(1).setAudioAttributes(new AudioAttributes.Builder()
                .setUsage(AudioAttributes.USAGE_ASSISTANCE_SONIFICATION).setContentType(AudioAttributes.CONTENT_TYPE_SONIFICATION).build()).build();
            pool.setOnLoadCompleteListener((p,id,status)->{
                if(pool!=p||h.isDestroyed())return;
                if(status==0){
                    sound=id;
                    if(preview){Identity.prefs(h).edit().putInt("click",4).apply();play(h);}
                }else if(preview)Toast.makeText(h,"Cannot play this audio format",Toast.LENGTH_LONG).show();
            });
            pool.load(f.getAbsolutePath(),1);
        }catch(RuntimeException e){release();}
    }
    void release(){if(pool!=null){pool.release();pool=null;sound=0;}if(player!=null){player.release();player=null;}}
    void play(Main h){
        int option=Identity.prefs(h).getInt("click",0);
        if(option==4){
            if(pool!=null&&sound!=0)pool.play(sound,.45f,.45f,1,0,1f);
            return;
        }
        if(option<1||option>3)return;
        try{
            if(player==null)player=new ToneGenerator(AudioManager.STREAM_SYSTEM,42);
            player.startTone(new int[]{0,ToneGenerator.TONE_PROP_BEEP,ToneGenerator.TONE_PROP_ACK,ToneGenerator.TONE_PROP_PROMPT}[option],90);
        }catch(RuntimeException unavailable){release();}
    }
    static void choices(Main h,LinearLayout box){
        box.addView(h.text("Button sounds",14));
        RadioGroup group=new RadioGroup(h);group.setOrientation(LinearLayout.HORIZONTAL);
        for(int i=0;i<4;i++){
            RadioButton b=new RadioButton(h);b.setId(android.view.View.generateViewId());
            b.setText(new String[]{"Off","Pip","Chirp","Bell"}[i]);group.addView(b);
            if(i==Identity.prefs(h).getInt("click",0))b.setChecked(true);
        }
        group.setOnCheckedChangeListener((g,id)->{
            Identity.prefs(h).edit().putInt("click",g.indexOfChild(g.findViewById(id))).apply();
            h.sounds.play(h);
        });
        box.addView(group);
        if(Identity.prefs(h).getInt("click",0)==4)box.addView(h.text("Custom sound active",13));
        box.addView(h.button("Use custom clip · up to 512 KB",()->{
            android.content.Intent pick=new android.content.Intent(android.content.Intent.ACTION_OPEN_DOCUMENT)
                .addCategory(android.content.Intent.CATEGORY_OPENABLE).setType("audio/*");
            try{h.startActivityForResult(pick,72);}catch(android.content.ActivityNotFoundException e){
                Toast.makeText(h,"No file picker installed",Toast.LENGTH_SHORT).show();
            }
        }),-1,h.dp(48));
    }
}
