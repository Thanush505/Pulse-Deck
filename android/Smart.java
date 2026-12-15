package app.pulsedeck.control;

import android.app.*;
import android.content.*;
import android.graphics.*;
import android.view.*;
import android.widget.*;
import android.util.Base64;
import android.os.Build;
import java.util.*;
import java.util.function.Consumer;
import org.json.*;

final class Smart {
    static boolean ready(Main h){
        if(h.link!=null&&h.link.secure()&&!h.link.device.isEmpty())return true;
        Share.note(h,"Approve trusted pairing using Wi-Fi or Auto USB first.");return false;
    }
    static JSONObject data(Object... fields){
        JSONObject o=new JSONObject();
        try{for(int i=0;i<fields.length;i+=2)o.put((String)fields[i],fields[i+1]);}
        catch(Exception e){throw new IllegalArgumentException();}
        return o;
    }
    static void call(Main h,Consumer<JSONObject> done,Object... fields){
        send(h,done,()->{},fields);
    }
    static void send(Main h,Consumer<JSONObject> done,Runnable failed,Object... fields){
        if(!ready(h)){failed.run();return;}
        Link pc=h.link;String body=data(fields).toString();
        h.worker.execute(()->{
            if(pc!=h.link||!h.visible){h.ui.post(failed);return;}
            try{
                JSONObject answer=pc.send("/smart",body);
                h.ui.post(()->{if(pc==h.link&&h.visible&&!h.isDestroyed())done.accept(answer);else failed.run();});
            }catch(Exception e){
                h.ui.post(()->{failed.run();if(pc==h.link&&h.visible)Share.note(h,"PC unavailable or request declined. Check Smart tools → Permissions.");});
            }
        });
    }
    static AlertDialog box(Main h,String title,LinearLayout content){
        ScrollView scroll=new ScrollView(h);scroll.addView(content);
        content.setPadding(h.dp(14),h.dp(8),h.dp(14),h.dp(12));
        AlertDialog dialog=new AlertDialog.Builder(h).setTitle(title).setView(scroll).setNegativeButton("Close",null).show();
        h.reveal(scroll,0);
        return dialog;
    }
    static void work(Main h,String id,String op){
        call(h,r->{
            LinearLayout content=h.box(1);
            if(r.optBoolean("quick")){
                Share.note(h,r.optString("status"));return;
            }
            TextView status=h.text(r.optString("status"),16);content.addView(status);
            AlertDialog d=box(h,"Workspaces",content);
            content.addView(h.button("Cancel run",()->call(h,x->status.setText(x.optString("status")),"feature","workspace","op","cancel")),-1,h.dp(48));
            JSONArray rows=r.optJSONArray("items");
            if(rows==null||rows.length()==0)content.addView(h.text("Save a workspace in Studio first.",15));
            if(rows!=null)for(int i=0;i<rows.length();i++){
                JSONObject w=rows.optJSONObject(i);
                LinearLayout row=h.box(0);content.addView(row,-1,-2);
                Button launch=h.button(w.optString("icon")+"  "+w.optString("name"),()->{d.dismiss();work(h,w.optString("id"),"run");});
                h.paint(launch,Color.parseColor(w.optString("color")));h.add(row,launch,3,56);
                if(w.optBoolean("snapshot"))h.add(row,h.button("Restore",()->{d.dismiss();work(h,w.optString("id"),"restore");}),1,56);
            }
            if(r.optBoolean("busy"))status.postDelayed(new Runnable(){
                public void run(){
                    if(d.isShowing()&&h.visible)call(h,x->{
                        status.setText(x.optString("status"));
                        if(x.optBoolean("busy"))status.postDelayed(this,800);
                    },"feature","workspace","op","status");
                }
            },800);
        },"feature","workspace","op",op,"id",id);
    }
    static void clips(Main h){
        call(h,r->{
            LinearLayout content=h.box(1);
            content.addView(h.text("Only entries shared in Studio appear here. Send reads your clipboard once.",14));
            EditText edit=new EditText(h);edit.setHint("Edit or paste text");edit.setSaveEnabled(false);
            edit.setImportantForAutofill(View.IMPORTANT_FOR_AUTOFILL_NO);edit.setMaxLines(5);content.addView(edit,-1,-2);
            ClipboardManager cm=h.getSystemService(ClipboardManager.class);
            LinearLayout buttons=h.box(0);content.addView(buttons,-1,-2);
            h.add(buttons,h.button("Send text",()->sendClip(h,edit.getText().toString(),"")),1,52);
            h.add(buttons,h.button("Copy here",()->cm.setPrimaryClip(ClipData.newPlainText("Pulse Deck",edit.getText()))),1,52);
            content.addView(h.button("Send current phone clipboard to PC",()->{
                try{
                    ClipData data=cm.getPrimaryClip();
                    if(data==null||data.getItemCount()==0){Share.note(h,"Clipboard empty");return;}
                    ClipData.Item first=data.getItemAt(0);
                    if(first.getUri()!=null&&data.getDescription().hasMimeType("image/*")){
                        Bitmap image=ImageDecoder.decodeBitmap(ImageDecoder.createSource(h.getContentResolver(),first.getUri()),(decoder,info,src)->{
                            int size=Math.max(info.getSize().getWidth(),info.getSize().getHeight());
                            decoder.setTargetSampleSize(Math.max(1,(size+239)/240));
                            decoder.setAllocator(ImageDecoder.ALLOCATOR_SOFTWARE);
                        });
                        java.io.ByteArrayOutputStream out=new java.io.ByteArrayOutputStream();
                        image.compress(Bitmap.CompressFormat.PNG,100,out);
                        sendClip(h,"","data:image/png;base64,"+Base64.encodeToString(out.toByteArray(),Base64.NO_WRAP));
                    }else if(first.getText()!=null)sendClip(h,first.getText().toString(),"");
                    else Share.note(h,"Copy text or a supported image first.");
                }catch(Exception error){Share.note(h,"Clipboard unavailable");}
            }),-1,h.dp(52));
            content.addView(h.button("Paste Windows clipboard into focused PC app",()->call(h,x->Share.note(h,"Sent Ctrl+V"),"feature","keyboard","op","key","key","V","mods",new JSONArray())),-1,h.dp(58));
            EditText search=new EditText(h);search.setHint("Search text, category or type");
            search.setSaveEnabled(false);content.addView(search,-1,-2);
            LinearLayout list=h.box(1);content.addView(list,-1,-2);
            search.addTextChangedListener(new android.text.TextWatcher(){
                public void beforeTextChanged(CharSequence s,int start,int count,int after){}
                public void onTextChanged(CharSequence s,int start,int before,int count){}
                public void afterTextChanged(android.text.Editable s){
                    for(int i=0;i<list.getChildCount();i++){
                        View row=list.getChildAt(i);
                        row.setVisibility(row.getTag().toString().toLowerCase(Locale.ROOT).contains(s.toString().toLowerCase(Locale.ROOT))?View.VISIBLE:View.GONE);
                    }
                }
            });
            if(r.optJSONArray("items")==null)return;
            JSONArray items=r.optJSONArray("items");
            for(int i=0;i<items.length();i++){
                JSONObject x=items.optJSONObject(i);
                String uri=x.optString("image"),text=x.optString("text");
                LinearLayout row=h.box(1);list.addView(row,-1,-2);
                row.setTag(text+" "+x.optString("category")+" "+x.optString("kind"));
                if(uri.isEmpty()){
                    Button b=h.button(text,()->edit.setText(text));b.setMaxLines(3);
                    row.addView(b,-1,h.dp(76));
                }else{
                    byte[] raw=Base64.decode(uri.substring(uri.indexOf(',')+1),Base64.DEFAULT);
                    ImageView pic=new ImageView(h);pic.setImageBitmap(BitmapFactory.decodeByteArray(raw,0,raw.length));
                    row.addView(pic,-1,h.dp(132));
                    row.addView(h.button("Copy image to phone",()->{
                        android.net.Uri local=ClipProvider.store(h,raw);
                        cm.setPrimaryClip(ClipData.newUri(h.getContentResolver(),"Pulse image",local));
                    }),-1,h.dp(50));
                }
            }
            AlertDialog d=box(h,"Shared clipboard",content);
            d.getWindow().addFlags(WindowManager.LayoutParams.FLAG_SECURE);
        },"feature","clipboard");
    }
    static void sendClip(Main h,String text,String image){
        call(h,r->Share.note(h,"Copied to Windows"),"feature","clipboard","op","send","text",text,"image",image);
    }
    static void lock(Main h){
        call(h,r->{
            LinearLayout content=h.box(1);
            content.addView(h.text(r.optString("status"),18));
            content.addView(h.button("Cancel countdown and pause 5 min",()->call(h,x->Share.note(h,x.optString("status")),"feature","lock","op","pause")),-1,h.dp(54));
            content.addView(h.button("Lock PC now",()->new AlertDialog.Builder(h).setMessage("Lock Windows now?").setPositiveButton("Lock",(a,b)->call(h,x->Share.note(h,x.optString("status")),"feature","lock","op","lock")).setNegativeButton("Cancel",null).show()),-1,h.dp(52));
            content.addView(h.text("Enable the connection monitor first for background presence. Stopping the beacon can start the countdown. Pause locking before you stop.",14));
            content.addView(h.button("Start connection monitor",()->Settings.start(h)),-1,h.dp(50));
            String beacon=r.optString("beacon");
            if(!beacon.isEmpty()){
                content.addView(h.button("Start low-power BLE beacon",()->{
                    if(Build.VERSION.SDK_INT>=31&&(h.checkSelfPermission("android.permission.BLUETOOTH_ADVERTISE")!=0||h.checkSelfPermission("android.permission.BLUETOOTH_CONNECT")!=0)){
                        h.requestPermissions(new String[]{"android.permission.BLUETOOTH_ADVERTISE","android.permission.BLUETOOTH_CONNECT"},26);return;
                    }
                    if(!MonitorService.running||MonitorService.connection!=h.link){Share.note(h,"Start the connection monitor first");return;}
                    h.startService(new Intent(h,MonitorService.class).putExtra("beacon",beacon));
                }),-1,h.dp(54));
                content.addView(h.button("Stop beacon",()->{if(MonitorService.running)h.startService(new Intent(h,MonitorService.class).putExtra("beacon",""));}),-1,h.dp(50));
            }
            JSONArray events=r.optJSONArray("events");
            for(int i=0;i<Math.min(5,events.length());i++)content.addView(h.text(events.optString(i),13));
            box(h,"Proximity Lock",content);
        },"feature","lock");
    }
}
