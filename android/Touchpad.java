package app.pulsedeck.control;

import android.app.AlertDialog;
import android.widget.*;
import android.view.*;
import org.json.JSONArray;

final class Touchpad extends View {
    final Main host;
    final Link link;
    float x,y,dx,dy;
    boolean moved,sending; volatile boolean closed;
    long down;
    boolean scrolling,drag,precise;float scrollY,wheel;
    Touchpad(Main h){
        super(h);host=h;link=h.link;
        setBackgroundColor(0xff30333c);
        setContentDescription("Slide to move, tap to click");
    }
    static void open(Main h){
        if(h.link!=null&&h.link.secure()&&!h.link.device.isEmpty())InputDeck.open(h,6);
        else legacy(h);
    }
    static void legacy(Main h){
        if(h.state==null||!h.state.optBoolean("pointer")){
            Toast.makeText(h,"Enable touchpad in Studio under PC tools",Toast.LENGTH_LONG).show();return;
        }
        Touchpad pad=new Touchpad(h);
        LinearLayout content=h.box(1),buttons=h.box(0);
        content.addView(h.text("Slide to move  ·  Tap to click",14));
        CheckBox dragMode=new CheckBox(h);dragMode.setText("Drag on release");
        dragMode.setOnCheckedChangeListener((v,on)->pad.drag=on);
        LinearLayout modes=h.box(0);
        CheckBox precision=new CheckBox(h);precision.setText("Precision");
        precision.setChecked(Identity.prefs(h).getBoolean("precision17",false));pad.precise=precision.isChecked();
        precision.setOnCheckedChangeListener((v,on)->{pad.precise=on;Identity.prefs(h).edit().putBoolean("precision17",on).apply();});
        modes.addView(dragMode);modes.addView(precision);content.addView(modes);
        content.addView(h.text("Two fingers to scroll",12));
        content.addView(pad,-1,h.dp(Math.max(96,Math.min(340,h.getResources().getConfiguration().screenHeightDp-330))));
        h.add(buttons,h.button("Left",()->pad.click("left")),2,48);
        h.add(buttons,h.button("Right",()->pad.click("right")),2,48);
        h.add(buttons,h.button("↑",()->pad.event("wheel",0,1)),1,48);
        h.add(buttons,h.button("↓",()->pad.event("wheel",0,-1)),1,48);
        content.addView(buttons);
        AlertDialog dialog=new AlertDialog.Builder(h).setView(content).setPositiveButton("Done",null).create();
        dialog.setOnDismissListener(d->pad.closed=true);
        dialog.show();
    }
    void click(String side){event(side,0,0);}
    void event(String mode,int a,int b){
        if(closed||host.link!=link||!host.visible)return;
        String data=new JSONArray().put(mode).put(a).put(b).toString();
        host.worker.execute(()->{
            if(closed)return;
            try{
                link.send("/pointer",data);
                if(mode.equals("move")||mode.equals("wheel"))host.ui.post(()->{sending=false;flush();});
            }catch(Exception e){
                closed=true;
                host.ui.post(()->Toast.makeText(host,"Touchpad stopped. Check Studio and reopen.",Toast.LENGTH_LONG).show());
            }
        });
    }
    int limit(float n){return Math.max(-500,Math.min(500,Math.round(n)));}
    void flush(){
        if(closed||sending||!moved)return;
        if(scrolling){
            int n=Math.max(-5,Math.min(5,(int)wheel));
            if(n!=0){wheel-=n;sending=true;event("wheel",0,n);}
            return;
        }
        if(drag)return;
        int a=limit(dx),b=limit(dy);
        if(a==0&&b==0)return;
        sending=true;dx-=a;dy-=b;event("move",a,b);
    }
    public boolean onTouchEvent(MotionEvent e){
        if(e.getActionMasked()==MotionEvent.ACTION_DOWN){
            x=e.getX();y=e.getY();dx=dy=wheel=0;moved=scrolling=false;down=e.getEventTime();
        }else if(e.getActionMasked()==MotionEvent.ACTION_MOVE){
            if(scrolling){
                if(e.getPointerCount()==2){
                    float center=(e.getY(0)+e.getY(1))/2;
                    wheel+=(scrollY-center)/host.dp(22);scrollY=center;flush();
                }
                return true;
            }
            float scale=(precise?.4f:1.6f)/getResources().getDisplayMetrics().density;
            dx+=(e.getX()-x)*scale;dy+=(e.getY()-y)*scale;x=e.getX();y=e.getY();
            moved|=Math.hypot(dx,dy)>(precise?1.5:6);flush();
        }else if(e.getActionMasked()==MotionEvent.ACTION_UP&&drag&&moved&&!scrolling){
            event("drag",limit(dx),limit(dy));
        }else if(e.getActionMasked()==MotionEvent.ACTION_UP&&!moved&&e.getEventTime()-down<300){
            Settings.feedback(host,this);click("left");
        }else if(e.getActionMasked()==MotionEvent.ACTION_POINTER_DOWN){
            moved=scrolling=true;dx=dy=0;scrollY=(e.getY(0)+e.getY(1))/2;
        }
        return true;
    }
}
