package app.pulsedeck.control;
import android.graphics.*;
import android.graphics.drawable.*;
import android.view.*;
import android.widget.*;
import org.json.JSONObject;

/** Presentation only. Icons follow Studio's default action order. */
final class Prism {
    static final int[] hues={0xff63f4de,0xffafa2ff,0xffffb781,0xff73caff,0xffeea5ff,0xff80eba9};
    static int glyph(String action){
        switch(action){
            case "Files": return R.drawable.pulse_files;
            case "Notes": return R.drawable.pulse_notes;
            case "Calculator": return R.drawable.pulse_calculator;
            case "Copy": return R.drawable.pulse_copy;
            case "Paste": return R.drawable.pulse_paste;
            case "Screenshot": return R.drawable.pulse_screenshot;
            case "Snap left": return R.drawable.pulse_snap_left;
            case "Snap right": return R.drawable.pulse_snap_right;
            case "Switch app": return R.drawable.pulse_switch_app;
            case "Save": return R.drawable.pulse_save;
            case "Find": return R.drawable.pulse_find;
            case "Undo": return R.drawable.pulse_undo;
            case "Select all": return R.drawable.pulse_select_all;
            case "New tab": return R.drawable.pulse_new_tab;
            case "Reopen tab": return R.drawable.pulse_reopen_tab;
            case "Clipboard": return R.drawable.pulse_clipboard;
            default:return 0;
        }
    }
    static final java.util.List<String> names=java.util.Arrays.asList("Files","Notes","Calculator","Copy","Paste","Screenshot","Snap left","Snap right","Switch app","Save","Find","Undo","Select all","New tab","Reopen tab","Clipboard");
    static final String symbols="▱✦✦⧉▣⌗◧◨⇄↓⌕↶☷＋↺▥";
    static boolean decorate(Main h,Button b,JSONObject t,String action,GradientDrawable bg){
        int index=names.indexOf(action);
        String icon=t.optString("icon");
        if(index<0||(!icon.isEmpty()&&!icon.equals(symbols.substring(index,index+1))))return false;
        Drawable glyph=h.getDrawable(glyph(action)).mutate();
        int color=b.getCurrentTextColor();
        if(t.has("tint"))color=Color.parseColor(t.optString("tint"));
        else if("#282932".equalsIgnoreCase(t.optString("color"))&&!"Glass".equals(h.state.optJSONObject("design").optString("theme"))){
            color=h.dialColor;
            if(color==0xffcffb78){
                color=hues[index%hues.length];
                bg.setOrientation(GradientDrawable.Orientation.TL_BR);
                bg.setColors(new int[]{Color.rgb(17+Color.red(color)/8,26+Color.green(color)/8,44+Color.blue(color)/8),0xff141e33});
            }
        }
        glyph.setTint(color);
        b.setCompoundDrawablesWithIntrinsicBounds(null,glyph,null,null);
        b.setCompoundDrawablePadding(h.dp(6));
        return true;
    }
    static final class Ribbon extends LinearLayout {
        final Paint pen=new Paint(Paint.ANTI_ALIAS_FLAG);
        final Path curves=new Path();
        Ribbon(Main h){
            super(h);setWillNotDraw(false);setGravity(Gravity.CENTER_VERTICAL);
            GradientDrawable bg=h.surfaceColor(0xff132640,18);
            bg.setOrientation(GradientDrawable.Orientation.TL_BR);
            bg.setColors(new int[]{0xff10273d,0xff202549});
            setBackground(bg);setClipToOutline(true);
            setPadding(h.dp(12),h.dp(6),h.dp(6),h.dp(6));
            pen.setStyle(Paint.Style.STROKE);
            h.root.addView(this,-1,-2);
        }
        protected void onSizeChanged(int w,int h,int oldWidth,int oldHeight){
            if(w<=0||h<=0)return;
            pen.setShader(new LinearGradient(0,0,w,0,new int[]{0x0065fbe1,0x1565fbe1,0x995adfff,0x58b895ff},null,Shader.TileMode.CLAMP));
            pen.setStrokeWidth(Math.max(1f,h/140f));curves.rewind();
            for(int i=0;i<15;i++){
                float t=i/14f;
                curves.moveTo(0,h*.9f);
                curves.cubicTo(w*.4f,h*(1.5f-t),w*.49f,h*(-1.1f+t*1.7f),w*.68f,h*(.48f+t*.39f));
                curves.quadTo(w*.79f,h*(1.5f-t*.25f),w,h*.16f);
            }
        }
        protected void onDraw(Canvas c){super.onDraw(c);c.drawPath(curves,pen);}
    }
    static final class Readout extends TextView {
        final String name;
        final Paint line=new Paint(Paint.ANTI_ALIAS_FLAG);
        final int hue;
        int level=-2;
        Readout(Main h,String key,int color){
            super(h);name=key;hue=color;
            setBackground(h.surfaceColor(0xff142039,13));setTextSize(13);
            setGravity(Gravity.CENTER);setPadding(0,0,0,h.dp(6));setTypeface(Typeface.MONOSPACE);
            setOnClickListener(v->Insights.show(h,name));
            line.setStrokeWidth(h.dp(3));line.setStrokeCap(Paint.Cap.ROUND);
            update(-1);
        }
        void update(int n){
            if(n==level)return;
            level=n;setText(name+" "+(n<0?"—":n+"%"));invalidate();
        }
        protected void onDraw(Canvas c){
            super.onDraw(c);
            float x=getWidth()*.14f,y=getHeight()*.79f;
            line.setColor(0x26ffffff);c.drawLine(x,y,getWidth()-x,y,line);
            line.setColor(hue);
            if(level>0)c.drawLine(x,y,x+(getWidth()-2*x)*Math.min(100,level)/100f,y,line);
        }
    }
}
