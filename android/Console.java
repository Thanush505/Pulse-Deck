package app.pulsedeck.control;
import android.app.*;
import android.graphics.*;
import android.graphics.drawable.*;
import android.view.*;
import android.widget.*;

final class Console {
    static void screen(Main h,boolean on){
        h.kiosk=on;
        Window w=h.getWindow();
        if(on)w.addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        else w.clearFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        w.getDecorView().setSystemUiVisibility(on?
            View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY|View.SYSTEM_UI_FLAG_HIDE_NAVIGATION|View.SYSTEM_UI_FLAG_FULLSCREEN:View.SYSTEM_UI_FLAG_VISIBLE);
    }
    static void displays(Main h){
        LinearLayout list=h.box(1);ScrollView scroll=new ScrollView(h);scroll.addView(list);
        AlertDialog dialog=new AlertDialog.Builder(h).setTitle("Displays").setView(scroll).setPositiveButton("Done",null).create();
        list.addView(h.text("Move the active Windows app",14));
        LinearLayout row=h.box(0);list.addView(row);
        h.add(row,h.button("← Left",()->h.request("/display","left")),1,52);
        h.add(row,h.button("Right →",()->h.request("/display","right")),1,52);
        for(String[] pair:new String[][]{{"Snap left","snap-left","Snap right","snap-right"},{"Maximize","maximize","Restore / min","restore-down"}}){
            LinearLayout actions=h.box(0);list.addView(actions,-1,-2);
            h.add(actions,h.button(pair[0],()->h.request("/display",pair[1])),1,50);
            h.add(actions,h.button(pair[2],()->h.request("/display",pair[3])),1,50);
        }
        list.addView(h.button("Open projection menu",()->h.request("/display","project")),-1,h.dp(52));
        TextView reading=h.text("Brightness on supported panels",14);list.addView(reading);
        SeekBar level=new SeekBar(h);level.setMin(10);level.setMax(100);level.setProgress(60);
        level.setOnSeekBarChangeListener(new SeekBar.OnSeekBarChangeListener(){
            public void onStartTrackingTouch(SeekBar s){h.tracking=true;}
            public void onProgressChanged(SeekBar s,int n,boolean user){reading.setText("Set brightness · "+n+"%");}
            public void onStopTrackingTouch(SeekBar s){h.tracking=false;h.request("/display","brightness="+s.getProgress());}
        });
        list.addView(level,-1,h.dp(54));
        dialog.setOnDismissListener(d->h.tracking=false);
        dialog.show();
    }
    static void card(Main h,View v,int color){
        GradientDrawable g=new GradientDrawable();g.setCornerRadius(h.dp(22));g.setColor(color);
        g.setStroke(h.dp(1),0x22888899);v.setBackground(g);
    }
}
