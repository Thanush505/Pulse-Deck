package app.pulsedeck.control;
import android.app.*;
import android.content.*;
import android.view.*;
import android.widget.*;
import org.json.*;
import java.util.*;

final class InputDeck {
    final Main h;
    final SharedPreferences prefs;
    final Dialog dialog;
    final LinearLayout panel,rows;
    final Set<String> mods=new LinkedHashSet<>();
    static final String[] layouts={"Standard","Numbers","Developer","Media","Custom","Combined","Pad"};
    static final String[] gestures={"Right click","Middle click","Keyboard","Pad","Off"};
    final TextView status;
    Pad pad;
    int page;
    static void open(Main h,int page){if(Smart.ready(h))new InputDeck(h,page);}
    InputDeck(Main host,int n){
        h=host;prefs=Identity.prefs(h);
        dialog=new Dialog(h,android.R.style.Theme_Material_NoActionBar);
        panel=h.box(1);panel.setBackgroundColor(h.ink);
        panel.setOnApplyWindowInsetsListener((v,i)->{
            v.setPadding(i.getSystemWindowInsetLeft(),i.getSystemWindowInsetTop(),i.getSystemWindowInsetRight(),i.getSystemWindowInsetBottom());return i;
        });
        LinearLayout top=h.box(0);panel.addView(top,-1,-2);
        status=h.text("",12);h.add(top,status,3,44);
        h.add(top,h.button("Options",this::options),2,44);
        h.add(top,h.button("Exit",dialog::dismiss),1,44);
        HorizontalScrollView tabs=new HorizontalScrollView(h);LinearLayout bar=h.box(0);
        for(int i=0;i<layouts.length;i++){
            int id=i;bar.addView(h.button(layouts[i],()->show(id)),h.dp(102),h.dp(46));
        }
        tabs.addView(bar);panel.addView(tabs,-1,-2);
        rows=h.box(1);panel.addView(rows,new LinearLayout.LayoutParams(-1,0,1));
        dialog.setContentView(panel);dialog.setOnDismissListener(d->{if(pad!=null)pad.release();mods.clear();});
        dialog.show();show(n);
        status.post(new Runnable(){public void run(){
            if(!dialog.isShowing())return;
            if(h.link==null||!h.visible){dialog.dismiss();return;}
            status.setText(h.retries>0?"Reconnecting":h.link.route()+" · "+h.link.latency+" ms · "+layouts[page]);
            status.postDelayed(this,1000);
        }});
    }
    void options(){
        LinearLayout list=h.box(1);
        String[] keys={"Sensitivity","Acceleration","Scroll speed"};
        int[] defaults={140,25,100};
        for(int i=0;i<keys.length;i++){
            String k=keys[i];SeekBar slider=new SeekBar(h);slider.setMax(300);
            slider.setMin(i==1?0:10);slider.setProgress(prefs.getInt(k,defaults[i]));
            list.addView(h.text(k,14));list.addView(slider,-1,h.dp(46));
            slider.setOnSeekBarChangeListener(new SeekBar.OnSeekBarChangeListener(){
                public void onProgressChanged(SeekBar v,int value,boolean user){prefs.edit().putInt(k,value).apply();}
                public void onStartTrackingTouch(SeekBar b){}public void onStopTrackingTouch(SeekBar b){}
            });
        }
        for(String name:new String[]{"Natural scrolling","Pad haptics"}){
            CheckBox c=new CheckBox(h);c.setText(name);c.setChecked(prefs.getBoolean(name,false));
            c.setOnCheckedChangeListener((v,on)->prefs.edit().putBoolean(name,on).apply());list.addView(c);
        }
        for(String name:new String[]{"Two fingers","Three fingers"}){
            list.addView(h.text(name+" · tap",14));Spinner picker=new Spinner(h);
            picker.setAdapter(new ArrayAdapter<String>(h,android.R.layout.simple_spinner_dropdown_item,gestures));
            picker.setSelection(prefs.getInt(name,name.startsWith("Two")?0:4));list.addView(picker,-1,h.dp(54));
            picker.setOnItemSelectedListener(new AdapterView.OnItemSelectedListener(){
                public void onItemSelected(AdapterView<?> v,View child,int i,long id){prefs.edit().putInt(name,i).apply();}
                public void onNothingSelected(AdapterView<?> v){}
            });
        }
        list.addView(h.text("Custom keys · space separated. Example Ctrl+C Alt+Tab Win+E",14));
        EditText field=new EditText(h);field.setText(prefs.getString("keys26","Ctrl+C Ctrl+V Ctrl+Z Win+E"));list.addView(field,-1,-2);
        list.addView(h.button("Save custom layout",()->{
            String value=field.getText().toString().trim();
            if(value.isEmpty()||value.length()>320){Share.note(h,"Use 1–320 characters");return;}
            prefs.edit().putString("keys26",value).apply();show(4);
        }),-1,h.dp(50));
        list.addView(h.button("Legacy text and snippets",()->Shortcuts.legacy(h)),-1,h.dp(48));
        Smart.box(h,"Input settings",list);
    }
    void key(String chord){
        String[] parts=chord.split("\\+");
        if(parts.length==0)return;
        Set<String> combined=new LinkedHashSet<>(mods);
        for(int i=0;i<parts.length-1;i++)combined.add(parts[i]);
        Smart.send(h,x->{},()->show(page),"feature","keyboard","op","key","mods",new JSONArray(combined),"key",parts[parts.length-1]);
    }
    void keys(LinearLayout box,String row){
        HorizontalScrollView scroll=new HorizontalScrollView(h);scroll.setFillViewport(true);
        LinearLayout line=h.box(0);scroll.addView(line);box.addView(scroll,-1,-2);
        String[] keys=row.split("\\s+");
        for(String k:keys){
            boolean mod=Arrays.asList("Ctrl","Shift","Win","Alt").contains(k);
            Button b=h.button(k,()->{});b.setTextSize(12);
            b.setOnClickListener(v->{
                Settings.feedback(h,v);
                if(mod){if(!mods.add(k))mods.remove(k);h.paint(b,mods.contains(k)?h.lime:h.panel);}
                else key(k);
            });
            LinearLayout.LayoutParams lp=new LinearLayout.LayoutParams(h.dp(Math.max(34,k.length()*8+14)),h.dp(47),1);
            lp.setMargins(2,3,2,3);line.addView(b,lp);
        }
    }
    void show(int n){
        if(pad!=null)pad.release();
        page=n;mods.clear();rows.removeAllViews();pad=null;
        if(n==6||n==5){
            pad=new Pad();rows.addView(pad,new LinearLayout.LayoutParams(-1,0,n==6?1:2));
            LinearLayout line=h.box(0);rows.addView(line,-1,-2);
            for(String mode:new String[]{"left","middle","right"})h.add(line,h.button(mode,()->pad.event(mode,0,0)),1,48);
            Button drag=h.button("Drag",()->{});h.add(line,drag,1,48);
            drag.setOnClickListener(v->{pad.drag=!pad.drag;h.paint(drag,pad.drag?h.lime:h.panel);});
            if(n==6)return;
        }
        ScrollView sc=new ScrollView(h);LinearLayout box=h.box(1);sc.addView(box);
        rows.addView(sc,new LinearLayout.LayoutParams(-1,0,n==5?3:1));
        keys(box,"Ctrl+C Ctrl+V Ctrl+Z Ctrl+S Alt+Tab");
        keys(box,"Ctrl Shift Alt Win Esc Tab Back Del");
        if(n==1){
            for(String line:new String[]{"Num7 Num8 Num9 Divide","Num4 Num5 Num6 Times","Num1 Num2 Num3 Minus","Num0 Decimal Enter Plus"})keys(box,line);
        }else if(n==3)keys(box,"Prev Play Next Stop Mute VolDown VolUp");
        else if(n==4)keys(box,prefs.getString("keys26","Ctrl+C Ctrl+V Ctrl+Z Win+E"));
        else{
            if(n==2)keys(box,"Ctrl+/ Ctrl+Shift+P Ctrl+Shift+F F5 F9 F10 F11");
            keys(box,"\u0060 [ ] ; ' , . / \\ = -");
            for(String line:new String[]{"1 2 3 4 5 6 7 8 9 0","Q W E R T Y U I O P","A S D F G H J K L","Z X C V B N M , .","Space Left Up Down Right Enter","Home End PgUp PgDn Insert","F1 F2 F3 F4 F5 F6","F7 F8 F9 F10 F11 F12"})keys(box,line);
        }
        box.addView(h.text("Modifiers stay selected locally. Each key sends one complete shortcut.",13));
        EditText field=new EditText(h);field.setHint("Type or paste Unicode text");field.setSingleLine();field.setSaveEnabled(false);
        field.setImportantForAutofill(View.IMPORTANT_FOR_AUTOFILL_NO);box.addView(field,-1,h.dp(58));
        box.addView(h.button("Insert text in focused PC app",()->Smart.call(h,x->field.setText(""),"feature","keyboard","op","type","text",field.getText().toString())),-1,h.dp(52));
        box.addView(h.button("Shared clipboard",()->Smart.clips(h)),-1,h.dp(52));
    }
    final class Pad extends View {
        final Link pc=h.link;
        float x,y,dx,dy;
        int fingers;
        long start;
        boolean moved,drag,held,pending,ended;
        Pad(){super(h);setBackgroundColor(0xff243447);setContentDescription("Move with one finger, scroll with two");}
        final Runnable keep=new Runnable(){public void run(){
            if(held&&h.visible&&pc==h.link&&dialog.isShowing()){event("keep",0,0);postDelayed(this,600);}
            else release();
        }};
        void failed(){
            removeCallbacks(keep);held=drag=pending=moved=false;dx=dy=0;
        }
        void event(String op,int a,int b){
            if(pc!=h.link||!dialog.isShowing())return;
            Smart.send(h,x->{},this::failed,"feature","mouse","op",op,"x",a,"y",b);
        }
        void release(){
            removeCallbacks(keep);
            if(held&&h.link==pc)Smart.call(h,x->{},"feature","mouse","op","up");
            held=false;
        }
        protected void onDetachedFromWindow(){release();super.onDetachedFromWindow();}
        void flush(){
            if(pending||!moved||h.link!=pc||!dialog.isShowing())return;
            boolean scroll=fingers==2;
            int a=scroll?GestureMath.scroll(dx):GestureMath.move(dx),b=scroll?GestureMath.scroll(dy):GestureMath.move(dy);
            if(a==0&&b==0){if(ended)release();return;}
            pending=true;dx-=a;dy-=b;
            Smart.send(h,r->{pending=false;flush();},this::failed,"feature","mouse","op",scroll?"scroll":"move","x",a,"y",b);
            postDelayed(()->{if(pending&&ended){release();pending=false;}},1700);
        }
        public boolean onTouchEvent(MotionEvent e){
            int action=e.getActionMasked(),count=e.getPointerCount();
            float nx=e.getX(),ny=e.getY();
            if(count==2){nx=(nx+e.getX(1))/2;ny=(ny+e.getY(1))/2;}
            if(action==MotionEvent.ACTION_DOWN){
                start=e.getEventTime();moved=ended=false;fingers=1;dx=dy=0;x=nx;y=ny;
            }else if(action==MotionEvent.ACTION_POINTER_DOWN){
                fingers=Math.max(count,fingers);x=nx;y=ny;dx=dy=0;release();
            }else if(action==MotionEvent.ACTION_MOVE&&fingers==count&&fingers<=2){
                float a=(nx-x)/getResources().getDisplayMetrics().density,b=(ny-y)/getResources().getDisplayMetrics().density;
                float distance=(float)Math.hypot(a,b);
                if(!moved&&distance<3)return true;
                moved=true;x=nx;y=ny;
                if(count==2){
                    float k=prefs.getInt("Scroll speed",100)/2200f*(prefs.getBoolean("Natural scrolling",false)?-1:1);
                    dx+=a*k;dy-=b*k;
                }else{
                    if(drag&&!held){event("hold",0,0);held=true;postDelayed(keep,600);}
                    float k=GestureMath.scale(distance,prefs.getInt("Sensitivity",140),prefs.getInt("Acceleration",25));
                    dx+=a*k;dy+=b*k;
                }
                flush();
            }else if(action==MotionEvent.ACTION_UP){
                ended=true;
                if(!pending)release();
                if(GestureMath.tap(moved,e.getEventTime()-start)){
                    if(prefs.getBoolean("Pad haptics",false))Settings.feedback(h,this);
                    if(fingers==1)event("left",0,0);
                    else if(fingers<=3)switch(prefs.getInt(fingers==2?"Two fingers":"Three fingers",fingers==2?0:4)){
                        case 0:event("right",0,0);break;
                        case 1:event("middle",0,0);break;
                        case 2:show(0);break;
                        case 3:show(6);break;
                    }
                }
            }else if(action==MotionEvent.ACTION_CANCEL){release();dx=dy=0;moved=false;}
            return true;
        }
    }
}
