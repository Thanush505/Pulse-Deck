package app.pulsedeck.control;

import android.app.AlertDialog;
import android.content.*;
import android.net.Uri;
import android.widget.*;
import android.database.Cursor;
import android.provider.OpenableColumns;
import java.io.*;
import java.util.*;
import org.json.JSONObject;

final class Share {
    static void note(Main h,String message){Toast.makeText(h,message,Toast.LENGTH_LONG).show();}
    static void pick(Main h){
        if(h.link==null||!h.link.secure()||h.link.device.isEmpty()){
            note(h,"Use trusted HTTPS pairing first.");return;
        }
        new AlertDialog.Builder(h).setTitle("Send one file to PC")
            .setMessage("In Studio → Devices, select Allow file for this phone. Choose a PDF, PNG, JPEG or UTF-8 text file up to 2 MiB.")
            .setNegativeButton("Cancel",null).setPositiveButton("Choose file",(d,w)->{
                h.fileTarget=h.link;
                Intent pick=new Intent(Intent.ACTION_OPEN_DOCUMENT).addCategory(Intent.CATEGORY_OPENABLE).setType("*/*");
                pick.putExtra(Intent.EXTRA_MIME_TYPES,new String[]{"text/plain","application/pdf","image/png","image/jpeg"});
                try{h.startActivityForResult(pick,73);}catch(ActivityNotFoundException e){h.fileTarget=null;note(h,"No file picker available");}
            }).show();
    }
    static void selected(Main h,Uri uri){
        Link pc=h.fileTarget;h.fileTarget=null;
        if(pc==null||pc!=h.link||uri==null||!"content".equals(uri.getScheme()))return;
        h.worker.execute(()->{
            try{
                String name="";
                try(Cursor c=h.getContentResolver().query(uri,new String[]{OpenableColumns.DISPLAY_NAME},null,null,null)){
                    if(c!=null&&c.moveToFirst())name=c.getString(0);
                }
                int dot=name.lastIndexOf('.');
                String ext=name.substring(dot+1).toLowerCase(Locale.ROOT);
                if(dot<1||!ext.matches("txt|pdf|png|jpe?g"))throw new IOException();
                String base=name.substring(0,dot).replaceAll("[^a-zA-Z0-9 _-]","_").trim();
                String filename=(base.isEmpty()?"File":base.substring(0,Math.min(72,base.length())))+"."+ext;
                ByteArrayOutputStream buffer=new ByteArrayOutputStream();
                try(InputStream in=h.getContentResolver().openInputStream(uri)){
                    byte[] part=new byte[16384];
                    for(int n;(n=in.read(part))!=-1;){
                        if(buffer.size()+n>2097152)throw new IOException();
                        buffer.write(part,0,n);
                    }
                }
                if(buffer.size()==0)throw new IOException();
                byte[] bytes=buffer.toByteArray();
                h.ui.post(()->{
                    if(h.link!=pc||h.isDestroyed()||h.isFinishing())return;
                    new AlertDialog.Builder(h).setTitle("Send "+filename+"?")
                        .setMessage(bytes.length+" bytes to "+pc.active+"\nAvailable in Studio for five minutes.")
                        .setNegativeButton("Cancel",null).setPositiveButton("Send",(d,w)->{
                            if(pc!=h.link)return;
                            note(h,"Sending file…");h.worker.execute(()->send(h,pc,filename,bytes));
                        }).show();
                });
            }catch(Exception e){h.ui.post(()->note(h,"Choose a readable, nonempty PDF, JPG, PNG or TXT up to 2 MiB."));}
        });
    }
    static void send(Main h,Link pc,String name,byte[] bytes){
        try{
            byte[] digest=java.security.MessageDigest.getInstance("SHA-256").digest(bytes);
            StringBuilder hex=new StringBuilder();
            for(byte b:digest)hex.append(String.format(Locale.ROOT,"%02x",b&255));
            String body=new JSONObject().put("name",name).put("content","FILE_BYTES").put("sha256",hex.toString()).toString().replace("\"FILE_BYTES\"","\""+android.util.Base64.encodeToString(bytes,android.util.Base64.NO_WRAP)+"\"");
            if(!pc.send("/upload",body).optString("sha256").equals(hex.toString()))throw new IOException();
            h.ui.post(()->note(h,"File received. Download it in Studio → Devices."));
        }catch(Exception e){h.ui.post(()->note(h,"Transfer unconfirmed. Check Studio, file format and permission before retrying."));}
    }
}
