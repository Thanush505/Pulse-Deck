package app.pulsedeck.control;
import android.app.*;
import android.content.*;
import android.widget.*;
import java.util.*;
import org.json.*;

final class Computers {
    static List<String> saved(Context c){
        SharedPreferences p=Identity.prefs(c);
        ArrayList<String> list=new ArrayList<>();
        String current=p.getString("computer","");
        if(!current.isEmpty())list.add(current);
        for(String pc:p.getStringSet("computers",Collections.emptySet()))if(!list.contains(pc))list.add(pc);
        return list;
    }
    static String id(String pc){
        try{return new JSONArray(pc).getString(2);}catch(Exception e){return pc;}
    }
    static String label(Context c,String pc){
        try{
            String alias=Identity.prefs(c).getString("alias."+id(pc),"");
            String addr=new JSONArray(pc).getString(0).replace("https://","").replace(":8766","");
            return (alias.isEmpty()?addr:alias+" · "+addr)+"  /  "+id(pc).substring(0,8);
        }catch(Exception e){return "Invalid entry";}
    }
    static void remember(Context c,String pc){
        Set<String> all=new HashSet<>(saved(c));
        all.removeIf(s->id(s).equals(id(pc)));
        all.add(pc);
        Identity.prefs(c).edit().putStringSet("computers",all).putString("computer",pc).apply();
    }
    static void forget(Main h,String pc){
        List<String> all=saved(h);all.remove(pc);
        Identity.prefs(h).edit().putStringSet("computers",new HashSet<>(all))
            .putString("computer",all.isEmpty()?"":all.get(0)).remove("alias."+id(pc)).apply();
        if(all.isEmpty())Identity.forget(h);
        h.home("Removed locally. Revoke this device in Studio.");
    }
    static void show(Main h){
        LinearLayout list=h.box(1);ScrollView scroll=new ScrollView(h);scroll.addView(list);
        AlertDialog dialog=new AlertDialog.Builder(h).setTitle("Switch PC").setView(scroll).setNegativeButton("Cancel",null).create();
        for(String pc:saved(h)){
            LinearLayout row=h.box(0);
            h.add(row,h.button(label(h,pc),()->{
                dialog.dismiss();h.disconnect();remember(h,pc);h.connect(pc);
            }),4,64);
            h.add(row,h.button("Edit",()->{
                dialog.dismiss();
                EditText alias=new EditText(h);alias.setHint("PC name");alias.setSingleLine();
                alias.setText(Identity.prefs(h).getString("alias."+id(pc),""));
                new AlertDialog.Builder(h).setTitle(label(h,pc)).setView(alias)
                    .setPositiveButton("Save",(d,w)->{
                        String name=alias.getText().toString().trim();
                        Identity.prefs(h).edit().putString("alias."+id(pc),name.substring(0,Math.min(28,name.length()))).apply();
                        show(h);
                    }).setNeutralButton("Forget",(d,w)->{
                        new AlertDialog.Builder(h).setMessage("Disconnect and forget "+label(h,pc)+"? Revoke this phone on the PC as well.")
                          .setPositiveButton("Forget",(a,b)->{h.disconnect();forget(h,pc);}).setNegativeButton("Cancel",null).show();
                    }).setNegativeButton("Cancel",null).show();
            }),1,52);
            list.addView(row);
        }
        list.addView(h.button("Pair another PC",()->{dialog.dismiss();h.disconnect();}),-1,h.dp(52));
        dialog.show();
    }
}
