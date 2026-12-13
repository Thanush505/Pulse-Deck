package app.pulsedeck.control;
import android.app.*;
import android.view.*;
import android.widget.*;
import java.util.*;
import org.json.*;

final class LayoutPrefs {
    static final String[] gestures={"Off","Previous page","Next page","Search","Mixer","Presenter","Pad","Virtual desktops","Performance","Floating controls","Radial menu"};
    static String key(Main h,int n){return "orientation."+n+"."+h.link.hash;}
    static void apply(Main h){
        if(h.link==null||h.state==null)return;
        int orientation=h.getResources().getConfiguration().orientation;
        String selected=Identity.prefs(h).getString(key(h,orientation),"");
        JSONArray pages=h.state.optJSONObject("design").optJSONArray("pages");
        for(int i=0;i<pages.length();i++)if(pages.optString(i).equals(selected)){
            h.profile=i;h.trail.clear();h.automatic=false;break;
        }
    }
    static void swipe(Main h,int direction){
        if(h.state==null)return;
        int count=h.state.optJSONObject("design").optJSONArray("pages").length();
        switch(Identity.prefs(h).getInt(new String[]{"twoLeft","twoRight","twoUp","twoDown"}[direction],0)){
            case 1:h.choose((h.profile+count-1)%count);break;
            case 2:h.choose((h.profile+1)%count);break;
            case 3:Shortcuts.search(h);break;
            case 4:h.mixer();break;
            case 5:new Presenter(h);break;
            case 6:Touchpad.open(h);break;
            case 7:Insights.desktops(h);break;
            case 8:Insights.show(h,"CPU");break;
            case 9:QuickDock.show(h,h.floating==null);break;
            case 10:Features.radial(h);break;
        }
    }
    static void show(Main h){
        if(h.state==null)return;
        JSONArray pages=h.state.optJSONObject("design").optJSONArray("pages");
        String[] choices=new String[pages.length()+1];choices[0]="Keep current page";
        for(int i=0;i<pages.length();i++)choices[i+1]=pages.optString(i);
        LinearLayout box=h.box(1);ScrollView scroll=new ScrollView(h);scroll.addView(box);
        Spinner[] list=new Spinner[6];
        String[] labels={"Portrait page","Landscape page","Two fingers left","Two fingers right","Two fingers up","Two fingers down"};
        String[] keys={key(h,1),key(h,2),"twoLeft","twoRight","twoUp","twoDown"};
        for(int i=0;i<6;i++){
            box.addView(h.text(labels[i],14));list[i]=new Spinner(h);
            list[i].setAdapter(new ArrayAdapter<String>(h,android.R.layout.simple_spinner_dropdown_item,i<2?choices:gestures));
            list[i].setSelection(i<2?Math.max(0,Arrays.asList(choices).indexOf(Identity.prefs(h).getString(keys[i],""))):Identity.prefs(h).getInt(keys[i],0));
            box.addView(list[i],-1,h.dp(48));
        }
        new AlertDialog.Builder(h).setTitle("Rotation & gestures").setView(scroll).setNegativeButton("Cancel",null)
            .setPositiveButton("Save",(d,w)->{
                android.content.SharedPreferences.Editor prefs=Identity.prefs(h).edit();
                for(int j=0;j<6;j++){
                    int n=list[j].getSelectedItemPosition();
                    if(j<2)prefs.putString(keys[j],n==0?"":choices[n]);
                    else prefs.putInt(keys[j],n);
                }
                prefs.apply();apply(h);h.refresh();
            }).show();
    }
}
