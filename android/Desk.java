package app.pulsedeck.control;

import android.app.AlertDialog;
import android.graphics.BitmapFactory;
import android.util.Base64;
import android.view.*;
import android.widget.*;
import java.util.*;
import org.json.*;

final class Desk {
    static void apps(Main h){
        Link pc=h.link;
        if(pc==null)return;
        LinearLayout list=h.box(1);
        ScrollView scroll=new ScrollView(h);scroll.addView(list);
        list.addView(h.text("Reading Windows app list…",15));
        AlertDialog dlg=new AlertDialog.Builder(h).setTitle("Open or switch apps").setView(scroll).setNegativeButton("Close",null).show();
        h.worker.execute(()->{
            try{
                JSONArray apps=pc.send("/apps","state").getJSONArray("apps");
                h.ui.post(()->{
                    if(h.link!=pc||!dlg.isShowing())return;
                    list.removeAllViews();
                    LinearLayout line=null;
                    for(int i=0;i<apps.length();i++){
                        if(i%2==0){line=h.box(0);list.addView(line,-1,-2);}
                        JSONObject app=apps.optJSONObject(i);
                        String name=app.optString("name"),icon=app.optString("icon");
                        Button b=h.button(name,()->{dlg.dismiss();if(h.link==pc)h.run(name);});
                        if(!app.optBoolean("available"))b.setText(name+"\nCheck install");
                        if(icon.startsWith("data:image/png;base64,")){
                            try{
                                byte[] data=Base64.decode(icon.substring(22),Base64.DEFAULT);
                                android.graphics.Bitmap image=BitmapFactory.decodeByteArray(data,0,data.length);
                                if(image!=null){
                                    android.graphics.drawable.BitmapDrawable dr=new android.graphics.drawable.BitmapDrawable(h.getResources(),image);
                                    dr.setBounds(0,0,h.dp(26),h.dp(26));b.setCompoundDrawables(null,dr,null,null);
                                }
                            }catch(IllegalArgumentException ignored){}
                        }
                        h.add(line,b,1,80);
                    }
                });
            }catch(Exception e){h.ui.post(()->{list.removeAllViews();list.addView(h.text("Check PC connection and version.",15));});}
        });
    }

    static String time(JSONObject state){
        JSONObject t=state==null?null:state.optJSONObject("countdown");
        if(t==null)return "—";
        int s=t.optInt("seconds");
        return s==0?"Done":String.format(Locale.ROOT,"%s%02d:%02d:%02d",t.optBoolean("running")?"":"Ⅱ ",s/3600,s/60%60,s%60);
    }
    static void watch(Main h,boolean timer){
        Link pc=h.link;
        LinearLayout list=h.box(1);ScrollView scroll=new ScrollView(h);scroll.addView(list);
        TextView status=h.text("",timer?25:16);list.addView(status);
        if(timer){
            EditText field=new EditText(h);field.setHint("Seconds · 1 to 86400");field.setInputType(2);field.setText("300");field.setSelectAllOnFocus(true);
            list.addView(field,-1,-2);
            LinearLayout presets=h.box(0);list.addView(presets,-1,-2);
            for(int minutes:new int[]{1,5,15,30})h.add(presets,h.button(minutes+"m",()->field.setText(String.valueOf(minutes*60))),1,46);
            list.addView(h.button("Start / replace shared timer",()->{
                String n=field.getText().toString();
                if(!n.matches("[1-9][0-9]{0,4}")||Integer.parseInt(n)>86400){field.setError("1–86400 seconds");return;}
                h.request("/timer","start="+n);
            }),-1,h.dp(50));
            LinearLayout row=h.box(0);list.addView(row,-1,-2);
            for(String op:new String[]{"Pause","Resume","Reset"})h.add(row,h.button(op,()->h.request("/timer",op.toLowerCase(Locale.ROOT))),1,50);
        }
        AlertDialog box=new AlertDialog.Builder(h).setTitle(timer?"PC countdown":"PC performance").setView(scroll).setPositiveButton("Close",null).show();
        Runnable update=new Runnable(){public void run(){
            if(!box.isShowing())return;
            if(h.link!=pc){box.dismiss();return;}
            JSONObject m=h.state==null?null:h.state.optJSONObject("metrics");
            if(timer)status.setText(time(h.state));
            else if(m!=null)status.setText("CPU "+m.optInt("cpu")+"%    RAM "+m.optInt("ram")+"%\nAvailable "+metric(m,"availableMiB")+" MiB\nGPU "+metric(m,"gpu")+"%    Disk "+metric(m,"disk")+"%\n\nNetwork · KiB/s\n↓ "+metric(m,"download")+"     ↑ "+metric(m,"upload")+"\n\nDisk · KiB/s\nRead "+metric(m,"readRate")+"    Write "+metric(m,"writeRate")+"\n\n"+pc.route()+" · "+pc.latency+" ms");
            status.postDelayed(this,500);
        }};
        box.setOnDismissListener(d->status.removeCallbacks(update));update.run();
    }
    static String metric(JSONObject m,String k){return m.isNull(k)?"—":m.optString(k);}
    static void keypad(Main h,LinearLayout box,EditText field){
        LinearLayout keys=h.box(1),controls=h.box(0),shelf=h.box(1);
        box.addView(controls,-1,-2);box.addView(keys,-1,-2);Clips clips=new Clips(h,box,field,shelf);
        keys.setVisibility(View.GONE);
        h.add(controls,h.button("123",()->keys.setVisibility(keys.getVisibility()==View.GONE?View.VISIBLE:View.GONE)),1,48);
        h.add(controls,h.button("Keep",clips::keep),1,48);
        h.add(controls,h.button("Clear",()->field.setText("")),1,48);
        String[] values={"7","8","9","4","5","6","1","2","3",".","0","⌫","-","+","/"};
        LinearLayout row=null;
        for(int i=0;i<values.length;i++){
            if(i%3==0){row=h.box(0);keys.addView(row,-1,-2);}
            String id="pad17."+i;
            Button key=h.button(Identity.prefs(h).getString(id,values[i]),()->{});
            key.setOnClickListener(v->{
                int x=Math.max(0,field.getSelectionStart()),y=Math.max(0,field.getSelectionEnd()),a=Math.min(x,y),b=Math.max(x,y);
                String value=key.getText().toString();
                if("⌫".equals(value)){
                    if(a==b&&a>0)a=Character.offsetByCodePoints(field.getText(),a,-1);
                    field.getText().delete(a,b);
                }else field.getText().replace(a,b,value);
            });
            if(i!=11)key.setOnLongClickListener(v->{
                EditText value=new EditText(h);value.setText(key.getText());value.setSelectAllOnFocus(true);
                new AlertDialog.Builder(h).setTitle("Key · 1–4 digits or symbols").setView(value).setNegativeButton("Cancel",null).setPositiveButton("Save",(d,w)->{
                    String s=value.getText().toString();
                    if(!s.matches("[0-9+*/.,%=()#:_-]{1,4}")){Toast.makeText(h,"Use digits or math symbols",Toast.LENGTH_SHORT).show();return;}
                    Identity.prefs(h).edit().putString(id,s).apply();key.setText(s);
                }).show();return true;
            });
            h.add(row,key,1,45);
        }
        keys.addView(h.text("Hold a key to edit it. Keep stores a clip until this panel closes.",12));
    }
}
