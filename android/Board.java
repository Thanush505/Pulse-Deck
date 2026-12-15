package app.pulsedeck.control;

import android.view.*;
import android.widget.*;
import android.graphics.*;
import android.os.*;
import org.json.*;
import java.util.Locale;

/** Same 12-track layout as Studio. Recalculate pixel bounds on rotation. */
final class Board extends ViewGroup {
    final Main host;
    Board(Main context){super(context);host=context;}
    float startX,startY;
    boolean swipe,two,ignore;
    public boolean dispatchTouchEvent(MotionEvent e){
        int action=e.getActionMasked();
        if(action==MotionEvent.ACTION_DOWN)two=false;
        if(action==MotionEvent.ACTION_POINTER_DOWN&&e.getPointerCount()==2&&!host.tracking){
            two=true;ignore=false;swipe=false;
            startX=(e.getX(0)+e.getX(1))/2;
            startY=(e.getY(0)+e.getY(1))/2;
            MotionEvent cancel=MotionEvent.obtain(e);cancel.setAction(MotionEvent.ACTION_CANCEL);
            super.dispatchTouchEvent(cancel);cancel.recycle();
            getParent().requestDisallowInterceptTouchEvent(true);return true;
        }
        if(two){
            if(e.getPointerCount()>2)ignore=true;
            if(!ignore&&action==MotionEvent.ACTION_POINTER_UP&&e.getPointerCount()==2){
                float dx=(e.getX(0)+e.getX(1))/2-startX;
                float dy=(e.getY(0)+e.getY(1))/2-startY;
                int dir=DeckMath.direction(dx,dy,host.dp(55));
                if(dir>=0)LayoutPrefs.swipe(host,dir);
                ignore=true;
            }
            if(action==MotionEvent.ACTION_UP||action==MotionEvent.ACTION_CANCEL)two=false;
            return true;
        }
        return super.dispatchTouchEvent(e);
    }
    int unit,gap;
    public boolean onInterceptTouchEvent(MotionEvent e){
        if(e.getActionMasked()==MotionEvent.ACTION_DOWN){
            startX=e.getX();startY=e.getY();swipe=false;
        }else if(e.getActionMasked()==MotionEvent.ACTION_MOVE&&e.getPointerCount()==1){
            float dx=Math.abs(e.getX()-startX),dy=Math.abs(e.getY()-startY);
            if(dx>host.dp(18)&&dx>2*dy)swipe=true;
        }
        return swipe;
    }
    public boolean onTouchEvent(MotionEvent e){
        if(e.getActionMasked()==MotionEvent.ACTION_UP&&swipe&&host.state!=null){
            float dx=e.getX()-startX;
            if(Math.abs(dx)>host.dp(55)&&Math.abs(dx)>2*Math.abs(e.getY()-startY)){
                int count=host.state.optJSONObject("design").optJSONArray("pages").length();
                host.choose((host.profile+(dx<0?1:-1)+count)%count);
                Settings.feedback(host,this);
            }
        }
        return true;
    }
    protected void onMeasure(int w,int h){
        android.content.res.Configuration config=getResources().getConfiguration();
        gap=host.state==null?8:host.state.optJSONObject("design").optInt("gap",8);
        unit=config.smallestScreenWidthDp>=600?Math.max(24,Math.min(42,(config.screenHeightDp-300)/12)):config.screenWidthDp>config.screenHeightDp?20:24;
        if(host.stage)unit=Math.max(18,Math.min(54,(config.screenHeightDp-64)/12));
        int width=MeasureSpec.getSize(w),bottom=0;
        for(int i=0;i<getChildCount();i++){
            View v=getChildAt(i);JSONArray r=(JSONArray)v.getTag();
            int vw=Math.max(1,r.optInt(2)*width/12-host.dp(gap)),vh=host.dp(r.optInt(3)*unit-gap);
            v.measure(MeasureSpec.makeMeasureSpec(vw,MeasureSpec.EXACTLY),MeasureSpec.makeMeasureSpec(vh,MeasureSpec.EXACTLY));
            bottom=Math.max(bottom,r.optInt(1)+r.optInt(3));
        }
        setMeasuredDimension(width,host.dp(bottom*unit));
    }
    protected void onLayout(boolean change,int l,int t,int r,int b){
        for(int i=0;i<getChildCount();i++){
            View v=getChildAt(i);JSONArray rect=(JSONArray)v.getTag();
            int x=rect.optInt(0)*(r-l)/12+host.dp(gap)/2,y=host.dp(rect.optInt(1)*unit)+host.dp(gap)/2;
            v.layout(x,y,x+v.getMeasuredWidth(),y+v.getMeasuredHeight());
        }
    }
    static String battery(Main host){
        BatteryManager service=host.getSystemService(BatteryManager.class);
        int n=service==null?-1:service.getIntProperty(BatteryManager.BATTERY_PROPERTY_CAPACITY);
        return n>=0&&n<=100?(service.isCharging()?"⚡ ":"")+n+"%":"—";
    }
    static class Knob extends View {
        final Main host;
        final String app,title;
        final boolean master,vertical;
        final int surface,radius;
        int level=-1,goal=-1;
        android.animation.ValueAnimator anim;
        void move(int value){
            if(goal==value)return;
            goal=value;
            if(anim!=null)anim.cancel();
            if(value<0||level<0||!host.motion()){level=value;invalidate();return;}
            anim=android.animation.ValueAnimator.ofInt(level,value);anim.setDuration(200);
            anim.addUpdateListener(a->{level=(int)a.getAnimatedValue();invalidate();});anim.start();
        }
        boolean dragging;
        final Paint paint=new Paint(Paint.ANTI_ALIAS_FLAG);
        Knob(Main main,JSONObject tile){
            super(main);host=main;app=tile.optString("channel");
            vertical="Fader".equals(tile.optString("kind"));
            master=vertical||"Master dial".equals(tile.optString("kind"));
            title=tile.optString("label").isEmpty()?(master?"Volume":app):tile.optString("label");
            radius=host.dp(tile.optInt("radius",16));surface=Color.parseColor(tile.optString("color"));
            setContentDescription(title+" volume");
            host.dashboard.meters.add(()->{
                if(!dragging){
                    JSONObject mixer=host.state.optJSONObject("mixer");
                    move(master?host.state.optInt("volume",-1):mixer==null?-1:mixer.optInt(app,-1));
                }
            });
        }
        protected void onDetachedFromWindow(){
            if(anim!=null)anim.cancel();
            if(dragging){host.tracking=false;dragging=false;}
            super.onDetachedFromWindow();
        }
        protected void onDraw(Canvas c){
            float w=getWidth(),h=getHeight(),x=w/2,y=(h-host.dp(20))/2;
            float r=Math.min(Math.min(x,y)-host.dp(5),host.dp(52));
            paint.setStyle(Paint.Style.FILL);paint.setColor(surface);
            if("Glass".equals(host.state.optJSONObject("design").optString("theme")))paint.setAlpha(198);
            c.drawRoundRect(0,0,w,h,radius,radius,paint);
            if(vertical){
                float l=w*.16f,t=host.dp(9),bottom=h-host.dp(9),bar=host.dp(7);
                paint.setColor(0x66888899);c.drawRoundRect(l-bar,t,l+bar,bottom,bar,bar,paint);
                if(level>=0){
                    float pos=bottom-(bottom-t)*level/100f;
                    paint.setColor(host.dialColor);c.drawRoundRect(l-bar,pos,l+bar,bottom,bar,bar,paint);
                    paint.setColor(0xffffffff);c.drawCircle(l,pos,bar,paint);
                }
                paint.setColor(Color.luminance(surface)>.42?host.ink:Color.WHITE);
                paint.setTextAlign(Paint.Align.CENTER);paint.setTextSize(host.dp(15));
                c.drawText(level<0?"—":level+"%",w*.62f,h/2,paint);
                paint.setTextSize(host.dp(11));
                c.drawText(android.text.TextUtils.ellipsize(title,new android.text.TextPaint(paint),w*.65f,android.text.TextUtils.TruncateAt.END).toString(),w*.62f,h/2+host.dp(16),paint);
                return;
            }
            paint.setStyle(Paint.Style.STROKE);paint.setStrokeCap(Paint.Cap.ROUND);paint.setStrokeWidth(host.dp(4));
            paint.setColor(0x66888899);c.drawArc(x-r,y-r,x+r,y+r,135,270,false,paint);
            if(level>=0){
                paint.setColor(host.dialColor);c.drawArc(x-r,y-r,x+r,y+r,135,2.7f*level,false,paint);
            }
            paint.setStyle(Paint.Style.FILL);paint.setColor(Color.luminance(surface)>.42?host.ink:Color.WHITE);
            paint.setTextSize(host.dp(12));paint.setTextAlign(Paint.Align.CENTER);
            c.drawText(level<0?"—":level+"%",x,y+host.dp(4),paint);
            String label=android.text.TextUtils.ellipsize(title,new android.text.TextPaint(paint),w-host.dp(8),android.text.TextUtils.TruncateAt.END).toString();
            c.drawText(label,x,h-host.dp(8),paint);
        }
        public boolean onTouchEvent(MotionEvent e){
            if(level<0){if(e.getAction()==0)Toast.makeText(host,master?"Volume unavailable":"Start audio in "+app,Toast.LENGTH_SHORT).show();return true;}
            getParent().requestDisallowInterceptTouchEvent(true);
            if(e.getPointerCount()>1||e.getAction()==MotionEvent.ACTION_CANCEL){dragging=false;host.tracking=false;host.refresh();return true;}
            if(!dragging&&e.getAction()!=MotionEvent.ACTION_DOWN)return true;
            goal=-1;if(anim!=null)anim.cancel();dragging=true;host.tracking=true;
            level=vertical?DeckMath.fader(e.getY(),host.dp(9),getHeight()-host.dp(9)):
                DeckMath.dial(e.getX()-getWidth()/2f,e.getY()-(getHeight()-host.dp(20))/2f,level);
            invalidate();
            if(e.getAction()==MotionEvent.ACTION_UP){
                dragging=false;host.tracking=false;
                if(master){host.run("volume="+level);return true;}
                try{host.request("/mixer",new JSONObject().put("name",app).put("value",level).toString());}
                catch(JSONException ignored){}
            }
            return true;
        }
    }
}
