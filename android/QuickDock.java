package app.pulsedeck.control;

import android.app.AlertDialog;
import android.graphics.Typeface;
import android.view.*;
import android.widget.*;
import org.json.JSONArray;
import java.util.ArrayList;

final class QuickDock {
    static final String[] tools={"Find","Mute","Wheel","Mix","Clips","File","Alerts","Apps","Stats","Desks","Timer"};
    static int slot(Main h,int i){
        int n=Identity.prefs(h).getInt(key(h)+".tool"+i,i);
        return n>=0&&n<tools.length?n:i;
    }
    static String key(Main h){return "launch20."+h.link.hash;}
    static void setup(Main h){
        if(h.state==null||h.link==null)return;
        JSONArray pages=h.state.optJSONObject("design").optJSONArray("pages");
        ArrayList<String> names=new ArrayList<>();names.add("Use rotation settings");
        for(int i=0;i<pages.length();i++)names.add(pages.optString(i));
        LinearLayout box=h.box(1);
        Spinner list=new Spinner(h);list.setAdapter(new ArrayAdapter<>(h,android.R.layout.simple_spinner_dropdown_item,names));
        String k=key(h);
        list.setSelection(Math.max(0,names.indexOf(Identity.prefs(h).getString(k,""))));
        box.addView(h.text("First page on this PC",14));box.addView(list,-1,h.dp(52));
        CheckBox follow=new CheckBox(h);follow.setText("Follow automatic page rules on startup");
        follow.setChecked(Identity.prefs(h).getBoolean(k+".follow",false));box.addView(follow);
        CheckBox stage=new CheckBox(h);stage.setText("Start in Stage mode");stage.setChecked(Identity.prefs(h).getBoolean(k+".stage",false));box.addView(stage);
        CheckBox dock=new CheckBox(h);dock.setText("Show floating controls");dock.setChecked(Identity.prefs(h).getBoolean(k+".dock",false));box.addView(dock);
        CheckBox wifi=new CheckBox(h);wifi.setText("Prefer Wi-Fi in Auto USB mode");wifi.setChecked(h.link.preferWifi);box.addView(wifi);
        box.addView(h.text("Floating toolbar · left to right",15));
        Spinner[] slots=new Spinner[3];
        for(int i=0;i<3;i++){
            slots[i]=new Spinner(h);
            slots[i].setAdapter(new ArrayAdapter<String>(h,android.R.layout.simple_spinner_dropdown_item,tools));
            slots[i].setSelection(slot(h,i));box.addView(slots[i],-1,h.dp(48));
        }
        ScrollView settings=new ScrollView(h);settings.addView(box);
        new AlertDialog.Builder(h).setTitle("Startup & connection").setView(settings).setNegativeButton("Cancel",null).setPositiveButton("Save",(d,w)->{
            if(h.link==null||!k.equals(key(h)))return;
            for(int i=0;i<3;i++)Identity.prefs(h).edit().putInt(k+".tool"+i,slots[i].getSelectedItemPosition()).apply();
            Identity.prefs(h).edit().putString(k,list.getSelectedItemPosition()==0?"":list.getSelectedItem().toString())
              .putBoolean(k+".follow",follow.isChecked()).putBoolean(k+".stage",stage.isChecked()).putBoolean(k+".dock",dock.isChecked()).putBoolean(k+".wifi",wifi.isChecked()).apply();
            h.link.preferWifi=wifi.isChecked();h.link.nextProbe=0;show(h,dock.isChecked());
        }).show();
    }
    static void startup(Main h){
        String k=key(h);
        String target=Identity.prefs(h).getString(k,"");
        JSONArray names=h.state.optJSONObject("design").optJSONArray("pages");
        for(int i=0;i<names.length();i++)if(target.equals(names.optString(i))){h.profile=i;h.automatic=false;break;}
        if(Identity.prefs(h).getBoolean(k+".follow",false))h.automatic=true;
        Link pc=h.link;
        h.ui.post(()->{
            if(h.link!=pc||h.isDestroyed())return;
            if(Identity.prefs(h).getBoolean(k+".stage",false))h.stageMode(true);
            if(Identity.prefs(h).getBoolean(k+".dock",false))show(h,true);
        });
    }
    static void show(Main h,boolean on){
        if(h.floating!=null){h.surface.removeView(h.floating);h.floating=null;}
        if(!on||h.state==null)return;
        FrameLayout frame=h.surface;
        LinearLayout bar=h.box(0);h.floating=bar;Console.card(h,bar,0xf51a2333);bar.setElevation(h.dp(8));
        TextView grip=h.text("⠿",23);grip.setTypeface(Typeface.DEFAULT_BOLD);
        bar.addView(grip,h.dp(40),h.dp(52));

        Runnable[] actions={()->Shortcuts.search(h),()->h.run("Mute"),()->Features.radial(h),h::mixer,()->Shortcuts.keyboard(h),()->Share.pick(h),()->Features.alerts(h),()->Desk.apps(h),()->Insights.show(h,"CPU"),()->Insights.desktops(h),()->Desk.watch(h,true)};
        for(int i=0;i<4;i++){
            int n=slot(h,i);
            Button b=h.button(i==3?"×":tools[n],i==3?()->show(h,false):actions[n]);b.setPadding(0,0,0,0);b.setTextSize(12);b.setMinWidth(0);
            h.add(bar,b,i==3?2:3,44);
        }
        frame.addView(bar,new FrameLayout.LayoutParams(frame.getWidth()>0?Math.min(h.dp(306),frame.getWidth()):h.dp(306),h.dp(56)));
        bar.post(()->{bar.setX(Math.max(0,(frame.getWidth()-bar.getWidth())/2f));bar.setY(Math.max(0,frame.getHeight()-bar.getHeight()-h.dp(55)));});
        float[] offset=new float[2];
        grip.setOnTouchListener((v,e)->{
            if(e.getActionMasked()==MotionEvent.ACTION_DOWN){offset[0]=e.getRawX()-bar.getX();offset[1]=e.getRawY()-bar.getY();}
            if(e.getActionMasked()==MotionEvent.ACTION_MOVE){
                bar.setX(Math.max(0,Math.min(frame.getWidth()-bar.getWidth(),e.getRawX()-offset[0])));
                bar.setY(Math.max(0,Math.min(frame.getHeight()-bar.getHeight(),e.getRawY()-offset[1])));
            }
            return true;
        });
    }
}
