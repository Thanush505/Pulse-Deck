package app.pulsedeck.control;

import android.content.*;
import android.net.Uri;
import android.os.ParcelFileDescriptor;
import android.database.Cursor;
import java.io.*;

/** Only the current explicitly copied image, retained in memory for five minutes. */
public class ClipProvider extends ContentProvider {
    static byte[] bytes;
    static Uri current;
    static synchronized Uri store(Context h,byte[] data){
        Uri uri=Uri.parse("content://"+h.getPackageName()+".clip/"+java.util.UUID.randomUUID());
        current=uri;bytes=data;
        new android.os.Handler(android.os.Looper.getMainLooper()).postDelayed(()->{
            synchronized(ClipProvider.class){if(uri.equals(current)){bytes=null;current=null;}}
        },300000);
        return uri;
    }
    public boolean onCreate(){return true;}
    public String getType(Uri u){return "image/png";}
    public ParcelFileDescriptor openFile(Uri u,String mode)throws FileNotFoundException{
        synchronized(ClipProvider.class){
            if(!u.equals(current)||!mode.equals("r"))throw new FileNotFoundException();
            return openPipeHelper(u,"image/png",null,bytes,(out,uri,mime,opts,data)->{
                try(OutputStream s=new ParcelFileDescriptor.AutoCloseOutputStream(out)){s.write(data);}
                catch(IOException ignored){}
            });
        }
    }
    public Uri insert(Uri u,ContentValues v){throw new UnsupportedOperationException();}
    public int delete(Uri u,String s,String[] a){return 0;}
    public int update(Uri u,ContentValues v,String s,String[] a){return 0;}
    public Cursor query(Uri u,String[] p,String s,String[] a,String o){return null;}
}
