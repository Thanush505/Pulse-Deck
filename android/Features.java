package app.pulsedeck.control;
import android.app.*;
import android.widget.*;
import android.view.*;
import android.graphics.*;
import android.graphics.drawable.*;
import android.util.Base64;
import org.json.*;

final class Features {
    static void setup(Main h){
        if(Identity.prefs(h).getBoolean("walkthrough",false))return;
        new AlertDialog.Builder(h).setTitle("1 of 2  ·  Connect your PC")
            .setMessage("Start Pulse Deck on Windows. Choose a private Wi-Fi network or USB tethering. For Direct USB, use the matching PC shortcut and authorize your own PC.")
            .setPositiveButton("Next",(d,w)->new AlertDialog.Builder(h).setTitle("2 of 2  ·  Pair securely")
                .setMessage("In Studio choose Pair phone. Scan the private QR from your own PC. For automatic reconnection, request trusted pairing in Settings and compare both device IDs.")
                .setPositiveButton("Scan QR",(a,b)->{done(h);h.scan();})
                .setNegativeButton("Other options",(a,b)->done(h)).show())
            .setNegativeButton("Skip",(d,w)->done(h)).show();
    }
    static void done(Main h){Identity.prefs(h).edit().putBoolean("walkthrough",true).apply();}
    static void gestures(Main h,Button b,JSONObject t,String single){
        String twice=t.optString("double"),hold=t.optString("hold");
        if(twice.isEmpty()&&hold.isEmpty())return;
        class Handler implements View.OnClickListener,View.OnLongClickListener,Runnable {
            boolean waiting;
            void cancel(){waiting=false;b.removeCallbacks(this);}
            void fire(String action){
                if(h.visible&&b.isAttachedToWindow()&&h.link!=null){Settings.feedback(h,b);if(action==null)h.enter(t.optInt("target"));else h.run(action);}
            }
            public void run(){if(waiting){waiting=false;fire(single);}}
            public void onClick(View v){
                if(twice.isEmpty()){fire(single);return;}
                if(waiting){cancel();fire(twice);}
                else{waiting=true;b.postDelayed(this,ViewConfiguration.getDoubleTapTimeout());}
            }
            public boolean onLongClick(View v){cancel();fire(hold);return true;}
        }
        Handler listener=new Handler();b.setOnClickListener(listener);
        if(!hold.isEmpty())b.setOnLongClickListener(listener);
    }
    static void radial(Main h){
        String[] actions={"Copy","Paste","Undo","Save","Find","Select all"};
        JSONArray custom=h.state.optJSONObject("design").optJSONArray("radial");
        if(custom!=null&&custom.length()==6)for(int n=0;n<6;n++)actions[n]=custom.optString(n,actions[n]);
        FrameLayout frame=new FrameLayout(h);
        AlertDialog d=new AlertDialog.Builder(h).setView(frame).create();
        int size=Math.min(324,Math.min(h.getResources().getConfiguration().screenWidthDp-68,h.getResources().getConfiguration().screenHeightDp-100));
        for(int i=0;i<=6;i++){
            final String name=i==6?"Done":actions[i];
            final boolean close=i==6;
            Button b=h.button(name,()->{d.dismiss();if(!close)h.run(name);});
            b.setTextSize(name.length()>12?10:12);b.setMaxLines(2);
            if(i==6)h.paint(b,h.lime);
            double a=i*Math.PI/3;
            FrameLayout.LayoutParams p=new FrameLayout.LayoutParams(h.dp(size/3),h.dp(48),Gravity.CENTER);
            b.setTranslationX(i==6?0:(float)(h.dp(size)*.32*Math.sin(a)));
            b.setTranslationY(i==6?0:(float)(-h.dp(size)*.34*Math.cos(a)));
            frame.addView(b,p);
        }
        frame.setMinimumHeight(h.dp(size));d.show();
    }
    static void artwork(Main h,Button b){
        JSONObject m=h.state.optJSONObject("playing");
        String encoded=m==null?"":m.optString("cover");
        b.setMaxLines(2);b.setText(m==null?"No playback":m.optString("title","No playback")+"\n"+m.optString("artist"));
        if(encoded.equals(b.getTag(android.R.id.icon)))return;
        b.setTag(android.R.id.icon,encoded);
        b.setCompoundDrawables(null,null,null,null);
        if(encoded.isEmpty())return;
        byte[] raw=Base64.decode(encoded,Base64.DEFAULT);
        Bitmap img=BitmapFactory.decodeByteArray(raw,0,raw.length);
        if(img!=null){
            BitmapDrawable pic=new BitmapDrawable(h.getResources(),img);pic.setBounds(0,0,h.dp(38),h.dp(38));
            b.setCompoundDrawables(null,pic,null,null);
        }
    }
    static int unread(Main h){
        JSONArray ids=h.state.optJSONArray("alertIds");
        if(ids==null)return 0;
        java.util.Set<String> current=new java.util.HashSet<>();
        int n=0;
        for(int i=0;i<ids.length();i++){
            current.add(ids.optString(i));if(!h.readAlerts.contains(ids.optString(i)))n++;
        }
        h.readAlerts.retainAll(current);return n;
    }
    static void alerts(Main h){
        if(h.state==null)return;
        Link pc=h.link;
        LinearLayout box=h.box(1),rows=h.box(1);ScrollView scroll=new ScrollView(h);scroll.addView(box);
        CheckBox filter=new CheckBox(h);filter.setText("Only unread Studio alerts");box.addView(filter);
        box.addView(rows);
        AlertDialog dlg=new AlertDialog.Builder(h).setTitle("Notification center").setView(scroll).setNegativeButton("Done",null).show();
        Runnable draw=new Runnable(){public void run(){
            if(pc!=h.link||h.state==null){dlg.dismiss();return;}
            rows.removeAllViews();
            JSONArray messages=h.state.optJSONArray("alerts"),ids=h.state.optJSONArray("alertIds");
            rows.addView(h.text("Studio · "+unread(h)+" unread",16));
            if(messages!=null&&ids!=null)for(int i=0;i<messages.length();i++){
                String id=ids.optString(i);boolean read=h.readAlerts.contains(id);
                if(filter.isChecked()&&read)continue;
                rows.addView(h.button((read?"✓  ":"●  ")+messages.optString(i),()->{
                    if(read)h.readAlerts.remove(id);else h.readAlerts.add(id);
                    run();h.refresh();
                }),-1,-2);
            }
            rows.addView(h.text("Overdue tasks",16));
            JSONArray agenda=h.state.optJSONArray("agenda");int count=0;
            if(agenda!=null)for(int i=0;i<agenda.length();i++){
                JSONObject task=agenda.optJSONObject(i);String due=task.optString("due");
                if(task.optString("kind").equals("Task")&&!task.optBoolean("done")&&!due.isEmpty()&&due.compareTo(h.state.optString("localTime"))<0){
                    count++;rows.addView(h.text(due.replace('T',' ')+"   "+task.optString("title"),14));
                }
            }
            if(count==0)rows.addView(h.text("No overdue tasks",14));
            rows.addView(h.button("Open tasks",()->{dlg.dismiss();Planner.show(h,"Tasks");}),-1,h.dp(46));
        }};
        filter.setOnCheckedChangeListener((v,on)->draw.run());draw.run();
        Runnable poll=new Runnable(){JSONObject previous=h.state;public void run(){
            if(pc!=h.link||h.isDestroyed()){dlg.dismiss();return;}
            if(h.visible&&previous!=h.state){previous=h.state;draw.run();}
            rows.postDelayed(this,2000);
        }};
        dlg.setOnDismissListener(d->rows.removeCallbacks(poll));rows.postDelayed(poll,2000);
    }
}
