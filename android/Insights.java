package app.pulsedeck.control;

import android.app.AlertDialog;
import android.graphics.*;
import android.view.*;
import android.widget.*;
import java.util.*;

final class Insights {
    static void desktops(Main h){
        Link pc=h.link;
        if(pc==null)return;
        LinearLayout box=h.box(1);ScrollView scroll=new ScrollView(h);scroll.addView(box);
        box.addView(h.text("Switch Windows workspaces. Task view shows the desktops on your PC.",14));
        for(String name:new String[]{"Task view","Previous desktop","Next desktop","New desktop","Close desktop"}){
            box.addView(h.button(name,()->{
                if(pc!=h.link)return;
                if(name.equals("Close desktop")){
                    new AlertDialog.Builder(h).setTitle("Close the active desktop?")
                        .setMessage("Windows will move its open windows to another desktop.")
                        .setNegativeButton("Cancel",null).setPositiveButton("Close desktop",(d,w)->{if(pc==h.link)h.run(name);}).show();
                }else h.run(name);
            }),-1,h.dp(54));
        }
        new AlertDialog.Builder(h).setTitle("Virtual desktops").setView(scroll).setNegativeButton("Done",null).show();
    }
    static void show(Main h,String initial){
        Link pc=h.link;
        if(pc==null)return;
        String[] names={"CPU","RAM","GPU","Disk"};
        LinearLayout box=h.box(1);ScrollView scroll=new ScrollView(h);scroll.addView(box);
        Spinner metric=new Spinner(h);
        metric.setAdapter(new ArrayAdapter<String>(h,android.R.layout.simple_spinner_dropdown_item,names));
        metric.setSelection(Math.max(0,Arrays.asList(names).indexOf(initial)));
        box.addView(metric,-1,h.dp(50));
        TextView value=h.text("",20),summary=h.text("",14);
        Chart chart=new Chart(h);
        box.addView(value);box.addView(chart,-1,h.dp(145));box.addView(summary);
        box.addView(h.text("Last 36 readings. Drag across the chart to inspect a sample. Gaps indicate missing data.",13));
        ToggleButton freeze=new ToggleButton(h);freeze.setTextOn("Resume live readings");freeze.setTextOff("Freeze chart");freeze.setChecked(false);
        box.addView(freeze,-1,h.dp(50));
        AlertDialog dialog=new AlertDialog.Builder(h).setTitle("Performance history").setView(scroll).setNegativeButton("Done",null).show();
        Runnable refresh=()->{
            int k=metric.getSelectedItemPosition();
            if(k<0||h.link!=pc)return;
            if(!freeze.isChecked()||chart.metric!=k){
                chart.index=-1;chart.metric=k;
                ArrayDeque<Integer> q=h.dashboard.history.get(names[k].toLowerCase(Locale.ROOT));
                chart.data=q==null?new int[0]:q.stream().mapToInt(Integer::intValue).toArray();
            }
            int i=chart.index<0?chart.data.length-1:chart.index;
            String reading=i<0||chart.data[i]<0?"—":chart.data[i]+"%";
            value.setText(names[k]+"    "+reading+(chart.index<0?"":"    ·    "+(i+1)+" / "+chart.data.length));
            summary.setText(DeckMath.summary(chart.data));chart.invalidate();
        };
        chart.setOnTouchListener((v,e)->{
            if(chart.data.length==0)return false;
            if(e.getActionMasked()==MotionEvent.ACTION_DOWN||e.getActionMasked()==MotionEvent.ACTION_MOVE){
                v.getParent().requestDisallowInterceptTouchEvent(true);
                freeze.setChecked(true);
                chart.index=Math.round(Math.max(0,Math.min(1,e.getX()/Math.max(1,v.getWidth())))*(chart.data.length-1));
                refresh.run();
            }
            return true;
        });
        freeze.setOnClickListener(v->refresh.run());
        metric.setOnItemSelectedListener(new AdapterView.OnItemSelectedListener(){
            public void onItemSelected(AdapterView<?> p,View v,int i,long id){freeze.setChecked(false);refresh.run();}
            public void onNothingSelected(AdapterView<?> p){}
        });
        Runnable poll=new Runnable(){public void run(){
            if(h.link!=pc||h.isDestroyed()){dialog.dismiss();return;}
            if(h.visible)refresh.run();
            value.postDelayed(this,1000);
        }};
        dialog.setOnDismissListener(d->value.removeCallbacks(poll));poll.run();
    }
    static final class Chart extends View {
        final Paint pen=new Paint(Paint.ANTI_ALIAS_FLAG);
        int[] data={};int index=-1,metric=-1;
        Chart(Main h){super(h);setBackgroundColor(0xff122033);pen.setStrokeWidth(h.dp(2));}
        protected void onDraw(Canvas c){
            float w=getWidth(),height=getHeight()-16f;
            pen.setColor(0xff293d54);
            for(int n=0;n<=4;n++)c.drawLine(0,8+n*height/4,w,8+n*height/4,pen);
            float step=w/Math.max(1,data.length-1),prev=-1;
            for(int i=0;i<data.length;i++){
                float x=i*step;
                if(index==i){pen.setColor(Color.WHITE);c.drawLine(x,0,x,getHeight(),pen);}
                if(data[i]<0){prev=-1;continue;}
                float y=8+height*(1-data[i]/100f);
                pen.setColor(0xff75e9ca);
                if(prev>=0)c.drawLine(x-step,prev,x,y,pen);
                c.drawCircle(x,y,index==i?8:3,pen);prev=y;
            }
        }
    }
}
