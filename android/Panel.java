package app.pulsedeck.control;

import android.graphics.*;
import android.graphics.drawable.*;
import android.util.Base64;
import android.view.*;
import android.widget.*;
import android.view.animation.*;
import java.nio.ByteBuffer;
import java.util.*;
import org.json.*;

final class Panel {
    final Main host;
    final Map<String,ArrayDeque<Integer>> history=new HashMap<>();
    final List<Runnable> meters=new ArrayList<>();
    final List<AnimatedImageDrawable> running=new ArrayList<>();
    JSONObject images=new JSONObject();
    Panel(Main activity){host=activity;}
    void clear(){
        for(AnimatedImageDrawable anim:running)anim.stop();
        running.clear();meters.clear();
    }
    void sample(JSONObject state){
        JSONObject data=state.optJSONObject("metrics");
        if(data==null)return;
        for(String key:new String[]{"cpu","ram","gpu","disk"}){
            ArrayDeque<Integer> list=history.computeIfAbsent(key,k->new ArrayDeque<>());
            list.add(data.optInt(key,-1));
            if(list.size()>36)list.remove();
        }
    }
    Drawable picture(String id,boolean wall)throws Exception{
        String uri=images.optString(id,"");
        if(uri.isEmpty())return null;
        byte[] raw=Base64.decode(uri.substring(uri.indexOf(',')+1),Base64.DEFAULT);
        Drawable img=ImageDecoder.decodeDrawable(ImageDecoder.createSource(ByteBuffer.wrap(raw)),(decoder,info,src)->{
            int w=info.getSize().getWidth(),h=info.getSize().getHeight();
            float scale=Math.min(1f,(wall?1440:host.dp(46))/(float)Math.max(w,h));
            decoder.setTargetSize(Math.max(1,Math.round(w*scale)),Math.max(1,Math.round(h*scale)));
        });
        if(img instanceof AnimatedImageDrawable){
            AnimatedImageDrawable a=(AnimatedImageDrawable)img;
            running.add(a);a.setRepeatCount(AnimatedImageDrawable.REPEAT_INFINITE);if(host.motion())a.start();
        }
        return img;
    }
    void start(JSONObject design,JSONArray pages)throws Exception{
        clear();
        Drawable wall=picture(design.optString("wallpaper"),true);
        if(wall!=null){wall.setColorFilter(0x55000000,PorterDuff.Mode.SRC_ATOP);host.root.setBackground(wall);}
        else if("Glass".equals(design.optString("theme"))){
            host.root.setBackground(new GradientDrawable(GradientDrawable.Orientation.TL_BR,
                new int[]{0xff193953,Color.parseColor(design.getString("background")),0xff35294d}));
        }
        else host.root.setBackgroundColor(Color.parseColor(design.getString("background")));
        host.more.removeAllViews();
        host.more.setVisibility(pages.length()>2?View.VISIBLE:View.GONE);
        for(int n=2;n<pages.length();n++){
            final int target=n;
            Button b=host.button(pages.getString(n),()->host.choose(target));
            if(n==host.profile)host.paint(b,host.dialColor);
            LinearLayout.LayoutParams tab=new LinearLayout.LayoutParams(host.dp(118),host.dp(48));
            tab.setMargins(host.dp(4),host.dp(4),host.dp(4),host.dp(4));
            b.setSelected(n==host.profile);host.more.addView(b,tab);
        }
    }
    Button build(JSONObject t,String action,JSONArray pages)throws Exception{
        String kind=t.optString("kind","Action");
        int target=t.optInt("target",0);
        String label=t.optString("label");
        if(label.isEmpty())label=kind.equals("Action")?action:kind.equals("Folder")?pages.getString(target):kind;
        final String title=label;
        Button b=host.button(title,()->{
            if(kind.equals("Workspace"))Smart.work(host,t.optString("channel"),t.optString("channel").isEmpty()?"list":"run");
            else if(kind.equals("Keyboard"))InputDeck.open(host,0);
            else if(kind.equals("Touchpad"))InputDeck.open(host,6);
            else if(kind.equals("Clipboard"))Smart.clips(host);
            else if(kind.equals("Proximity"))Smart.lock(host);
            else if(kind.equals("Countdown"))Desk.watch(host,true);
            else if(kind.equals("Overdue"))Planner.show(host,"Tasks");
            else if(kind.equals("Radial"))Features.radial(host);
            else if(kind.equals("Alerts"))Features.alerts(host);
            else if(kind.equals("Now playing"))host.run("Play / pause");
            else if(kind.equals("Tasks")||kind.equals("Calendar")||kind.equals("Pomodoro"))Planner.show(host,kind);
            else if(kind.equals("Folder"))host.enter(target);
            else if(kind.equals("Displays"))Console.displays(host);
            else if(kind.equals("Action"))host.run(action);
            else if(kind.equals("Volume"))host.mixer();
            else if(Arrays.asList("CPU","RAM","GPU","Disk").contains(kind))Insights.show(host,kind);
        });
        if(host.getResources().getConfiguration().smallestScreenWidthDp>=600)b.setTextSize(17);
        host.paint(b,Color.parseColor(t.getString("color")));
        GradientDrawable surface=(GradientDrawable)b.getBackground();
        surface.setCornerRadius(host.dp(t.optInt("radius",16)));
        if("Glass".equals(host.state.optJSONObject("design").optString("theme"))){
            int shade=Color.parseColor(t.getString("color"))&0xffffff;
            surface.setColors(new int[]{shade|0xea000000,shade|0x99000000});
            surface.setStroke(host.dp(1),0x40ffffff);
        }
        if(t.has("tint")){
            int base=Color.parseColor(t.getString("color"));
            int tint=Color.parseColor(t.getString("tint"));
            String finish=t.optString("finish");
            surface.setOrientation(GradientDrawable.Orientation.TL_BR);
            if("fade".equals(finish)){
                surface.setColors(new int[]{Color.rgb((Color.red(tint)+2*Color.red(base))/3,(Color.green(tint)+2*Color.green(base))/3,(Color.blue(tint)+2*Color.blue(base))/3),base});
            }else if("stripe".equals(finish)){
                surface.setOrientation(GradientDrawable.Orientation.LEFT_RIGHT);
                if(android.os.Build.VERSION.SDK_INT>=29)surface.setColors(new int[]{tint,tint,base,base},new float[]{0,.032f,.033f,1});
                else surface.setStroke(host.dp(2),tint);
            }else if("edge".equals(finish))surface.setStroke(host.dp(2),tint);
        }
        if(host.motion()){
            android.animation.StateListAnimator press=new android.animation.StateListAnimator();
            for(int i=0;i<2;i++){
                float scale=i==0?.965f:1f;
                android.animation.ObjectAnimator bounce=android.animation.ObjectAnimator.ofPropertyValuesHolder(b,
                    android.animation.PropertyValuesHolder.ofFloat(View.SCALE_X,scale),
                    android.animation.PropertyValuesHolder.ofFloat(View.SCALE_Y,scale));
                bounce.setInterpolator(new android.view.animation.DecelerateInterpolator());
                bounce.setDuration(i==0?70:165);
                press.addState(i==0?new int[]{android.R.attr.state_pressed}:new int[]{},bounce);
            }
            b.setStateListAnimator(press);
        }
        if(kind.equals("Action")||kind.equals("Folder"))Features.gestures(host,b,t,kind.equals("Folder")?null:action);
        if(kind.equals("Displays"))b.setText("▣  ◫\n"+title);
        else if(kind.equals("Radial"))b.setText("◉\n"+title);
        else if(kind.equals("Now playing"))meters.add(()->Features.artwork(host,b));
        else if(kind.equals("Alerts"))meters.add(()->{
            JSONArray alerts=host.state.optJSONArray("alerts");
            b.setMaxLines(3);b.setText(alerts==null||alerts.length()==0?"No alerts":Features.unread(host)+" unread\n"+alerts.optString(0));
        });
        else if(kind.equals("Action")||kind.equals("Folder")||Arrays.asList("Workspace","Keyboard","Clipboard","Proximity","Touchpad").contains(kind)){
            if(kind.equals("Proximity")||kind.equals("Workspace"))meters.add(()->{
                JSONObject state=host.state.optJSONObject("smart");
                if(state==null)return;
                JSONObject job=state.optJSONObject("workspace");
                String info=kind.equals("Proximity")?state.optString("lock"):job!=null&&job.optBoolean("busy")?job.optString("status"):"";
                b.setText((t.optString("image").isEmpty()?t.optString("icon")+"\n":"")+title+(info.isEmpty()?"":"\n"+info));
            });
            Drawable image=picture(t.optString("image"),false);
            if(image!=null){
                b.setCompoundDrawablesWithIntrinsicBounds(null,image,null,null);
                b.setPadding(0,host.dp(8),0,0);
            }else if(kind.equals("Action")&&Prism.decorate(host,b,t,action,surface)){
                b.setText(title);
            }else b.setText((kind.equals("Folder")?"▦ →":t.optString("icon","✦"))+"\n"+title);
        }else if(kind.equals("Tasks")||kind.equals("Calendar")||kind.equals("Pomodoro")){
            meters.add(()->b.setText(Planner.caption(host,kind,title)));
            if(kind.equals("Pomodoro"))b.setOnLongClickListener(v->{Planner.focusOptions(host);return true;});
        }else if(kind.equals("Mic level")){
            meters.add(()->{
                int n=host.state.optJSONObject("metrics").optInt("mic",-1);
                b.setText(n<0?"Mic unavailable":("Mic  "+n+"%\n"+"▰▰▰▰▰▰▰▰▰▰".substring(0,Math.min(10,(n+9)/10))));
            });
        }else if(kind.equals("Battery")){
            meters.add(()->{
                JSONObject m=host.state.optJSONObject("metrics");
                String pc=m.isNull("battery")?"—":m.optInt("battery")+"%";
                b.setText("Phone "+Board.battery(host)+"\nPC "+pc);
            });
        }else if(kind.equals("Countdown")){
            meters.add(()->b.setText(title+"\n"+Desk.time(host.state)));
        }else if(kind.equals("Network")){
            meters.add(()->{
                JSONObject m=host.state.optJSONObject("metrics");
                b.setText(title+"\n"+(m.isNull("download")?"—":"↓ "+m.optInt("download")+"  ↑ "+m.optInt("upload")+" KiB/s"));
            });
        }else if(kind.equals("Overdue")){
            meters.add(()->{
                JSONArray list=host.state.optJSONArray("agenda");
                int late=0;
                if(list!=null)for(int i=0;i<list.length();i++){
                    JSONObject item=list.optJSONObject(i);
                    String due=item.optString("due");
                    if("Task".equals(item.optString("kind"))&&!item.optBoolean("done")&&!due.isEmpty()
                        &&due.compareTo(host.state.optString("localTime"))<0)late++;
                }
                b.setText(title+"\n"+late);
            });
        }else if(kind.equals("Clock")){
            meters.add(()->b.setText(android.text.format.DateFormat.getTimeFormat(host).format(new Date())+"\n"+title));
        }else if(kind.equals("Volume")){
            meters.add(()->b.setText((host.state.isNull("volume")?"—":host.state.optInt("volume")+"%")+"\n"+title));
        }else{
            String field=kind.toLowerCase(Locale.ROOT);
            Bitmap chart=Bitmap.createBitmap(host.dp(78),host.dp(25),Bitmap.Config.ARGB_8888);
            BitmapDrawable graph=new BitmapDrawable(host.getResources(),chart);
            meters.add(()->{
                ArrayDeque<Integer> values=history.get(field);
                int last=values==null||values.isEmpty()?-1:values.peekLast();
                b.setText(title+"  "+(last<0?"—":last+"%"));
                if(last<0){b.setCompoundDrawables(null,null,null,null);return;}
                chart.eraseColor(Color.TRANSPARENT);
                Canvas c=new Canvas(chart);Paint p=new Paint(Paint.ANTI_ALIAS_FLAG);
                p.setColor(host.dialColor);p.setStrokeWidth(host.dp(2));
                int i=0;float old=-1,step=(chart.getWidth()-2f)/Math.max(1,values.size()-1);
                for(int val:values){
                    float y=val<0?-1:2+(chart.getHeight()-4)*(1-val/100f);
                    if(y>=0&&old>=0)c.drawLine(1+(i-1)*step,old,1+i*step,y,p);
                    old=y;i++;
                }
                b.setCompoundDrawablesWithIntrinsicBounds(null,graph,null,null);b.invalidate();
                b.setPadding(0,host.dp(10),0,0);
            });
        }
        JSONObject states=t.optJSONObject("states");
        if(states!=null){
            Map<String,Drawable> variants=new HashMap<>();
            for(Iterator<String> it=states.keys();it.hasNext();){
                String name=it.next();variants.put(name,picture(states.getString(name),false));
            }
            Drawable normal=b.getCompoundDrawables()[1];
            String[] previous={""};
            meters.add(()->{
                JSONObject smart=host.state.optJSONObject("smart");
                if(smart==null)return;
                JSONObject job=smart.optJSONObject("workspace");
                boolean active=kind.equals("Workspace")?job!=null&&job.optBoolean("busy")&&t.optString("channel").equals(job.optString("current")):
                    kind.equals("Proximity")?!smart.optString("lock").equals("Off"):
                    action.equals("Mute")?host.state.optBoolean("muted"):
                    action.equals("Play / pause")?host.state.optJSONObject("playing")!=null&&host.state.optJSONObject("playing").has("title"):
                    !t.optString("channel").isEmpty()&&t.optString("channel").equalsIgnoreCase(smart.optString("foreground"));
                String state=smart.optBoolean("paused")?"disabled":active?"active":"inactive";
                if(state.equals(previous[0]))return;
                previous[0]=state;
                Drawable current=variants.get(state);
                if(current==null&&!smart.optBoolean("paused"))current=variants.get("enabled");
                if(current==null)current=normal;
                if(variants.containsKey("pressed")){
                    StateListDrawable set=new StateListDrawable();
                    set.addState(new int[]{android.R.attr.state_pressed},variants.get("pressed"));
                    set.addState(new int[0],current==null?new ColorDrawable(0):current);current=set;
                }
                b.setCompoundDrawablesWithIntrinsicBounds(null,current,null,null);
            });
        }
        Animation effect=null;
        if(t.optString("animation").equals("Glow"))effect=new AlphaAnimation(1,.68f);
        if(t.optString("animation").equals("Float"))effect=new TranslateAnimation(0,0,0,-host.dp(4));
        if(effect!=null&&host.motion()){effect.setDuration(1100);effect.setRepeatMode(Animation.REVERSE);effect.setRepeatCount(-1);b.startAnimation(effect);}
        return b;
    }
}
