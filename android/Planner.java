package app.pulsedeck.control;

import android.app.AlertDialog;
import android.widget.*;
import org.json.*;
import java.util.Locale;

final class Planner {
    static String focus(JSONObject state){
        JSONObject f=state.optJSONObject("focus");
        if(f==null)return "Focus";
        int sec=f.optInt("remaining");
        return String.format(Locale.ROOT,"%s %02d:%02d",f.optBoolean("running")?"Ⅱ":"▷",sec/60,sec%60);
    }
    static String caption(Main host,String kind,String title){
        if(kind.equals("Pomodoro")){
            JSONObject f=host.state.optJSONObject("focus");
            return focus(host.state)+"\n"+(f==null?title:f.optString("phase")+" · "+f.optInt("round")+"/4");
        }
        JSONArray all=host.state.optJSONArray("agenda");
        int count=0;
        String next="";
        if(all!=null)for(int i=0;i<all.length();i++){
            JSONObject item=all.optJSONObject(i);
            if(kind.equals("Tasks")&&item.optString("kind").equals("Task")&&!item.optBoolean("done"))count++;
            if(kind.equals("Calendar")&&item.optString("kind").equals("Event")&&next.isEmpty()
                &&item.optString("due").compareTo(host.state.optString("localTime"))>=0)
                next=item.optString("due").substring(5).replace('T',' ');
        }
        return title+"\n"+(kind.equals("Tasks")?count+" open":next.isEmpty()?"No events":next);
    }
    static void show(Main host,String kind){
        if(host.state==null)return;
        if(kind.equals("Pomodoro")){
            host.run("Focus toggle");return;
        }
        LinearLayout list=host.box(1);
        ScrollView scroll=new ScrollView(host);scroll.addView(list);
        JSONArray all=host.state.optJSONArray("agenda");
        AlertDialog dialog=new AlertDialog.Builder(host).setTitle(kind).setView(scroll).setPositiveButton("Close",null).create();
        if(all!=null)for(int i=0;i<all.length();i++){
            JSONObject item=all.optJSONObject(i);
            boolean task=item.optString("kind").equals("Task");
            if(task!=kind.equals("Tasks"))continue;
            String label=item.optString("title")+"\n"+item.optString("due").replace('T',' ');
            if(task){
                boolean done=item.optBoolean("done");
                CheckBox box=new CheckBox(host);box.setChecked(done);box.setText(label);
                box.setOnClickListener(v->{
                    try{host.request("/task",new JSONObject().put("id",item.optInt("id")).put("done",!done).toString());}
                    catch(JSONException ignored){}
                    dialog.dismiss();
                });
                list.addView(box,-1,-2);
            }else list.addView(host.text(label,16));
        }
        if(list.getChildCount()==0)list.addView(host.text("Add items in Studio → Planner & snippets",15));
        dialog.show();
    }
    static void focusOptions(Main host){
        new AlertDialog.Builder(host).setTitle("Pomodoro").setItems(new String[]{"Start / pause","Next phase","Reset session"},
        (d,i)->host.run(new String[]{"Focus toggle","Focus next","Focus reset"}[i])).show();
    }
}
