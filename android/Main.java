package app.pulsedeck.control;

import android.app.*;
import android.os.*;
import android.view.*;
import android.graphics.*;
import android.graphics.drawable.GradientDrawable;
import android.widget.*;
import android.hardware.Camera;
import org.json.*;
import java.util.concurrent.*;
import com.google.zxing.*;
import com.google.zxing.common.HybridBinarizer;
import com.google.zxing.qrcode.QRCodeReader;

public class Main extends Activity {
    final Updates updates=new Updates(this);
    final Sounds sounds=new Sounds();
    final Handler ui=new Handler(Looper.getMainLooper());
    final ExecutorService worker=Executors.newSingleThreadExecutor();
    LinearLayout root,more,quick,floating;
    FrameLayout surface;
    int afterEdit=-1;
    boolean renderWarning;
    final DeckMath.StudioPage studioPage=new DeckMath.StudioPage();
    Board grid;
    final java.util.ArrayDeque<Integer> trail=new java.util.ArrayDeque<>();
    boolean kiosk,stage,previousKiosk;
    LinearLayout stageBar;
    TextView stageName;
    boolean motion(){
        return !eco() && android.animation.ValueAnimator.areAnimatorsEnabled()
            && !Identity.prefs(this).getBoolean("reduceMotion",false);
    }
    void reveal(View view,int direction){
        view.animate().cancel();
        view.setAlpha(1f);view.setTranslationX(0);view.setTranslationY(0);
        if(!motion())return;
        view.setTranslationX(direction*dp(16));
        if(direction==0)view.setTranslationY(dp(7));
        view.setAlpha(.68f);
        view.animate().translationX(0).translationY(0).alpha(1f)
            .setInterpolator(new android.view.animation.PathInterpolator(.2f,.75f,.25f,1f))
            .setDuration(195).start();
    }
    void connectionBadge(boolean retry){
        boolean light=state!=null&&state.optJSONObject("design")!=null&&"Light".equals(state.optJSONObject("design").optString("theme"));
        int tint=retry?(light?0xffa34308:0xffffbf79):(light?0xff086956:lime);
        GradientDrawable dot=new GradientDrawable();
        dot.setShape(GradientDrawable.OVAL);dot.setColor(tint);
        dot.setBounds(0,0,dp(7),dp(7));
        status.setCompoundDrawablesRelative(dot,null,null,null);
        status.setCompoundDrawablePadding(dp(5));
        status.setTextColor(tint);
        status.setContentDescription((retry?"Reconnecting. ":"Connected. ")+status.getText());
    }
    void stageMode(boolean on){
        if(on==stage)return;
        if(on)previousKiosk=kiosk;
        stage=on;
        Console.screen(this,on||previousKiosk);
        for(int i=0;i<root.getChildCount();i++){
            View child=root.getChildAt(i);
            boolean show=child==grid||(child==stageBar?on:!on);
            child.setVisibility(show?View.VISIBLE:View.GONE);
        }
        root.setPadding(dp(on?6:12),dp(on?2:16),dp(on?6:12),dp(on?2:16));
        grid.requestLayout();
        reveal(grid,0);
        ((ScrollView)root.getParent()).scrollTo(0,0);
        refresh();
    }
    void turn(int offset){
        if(state==null)return;
        int n=state.optJSONObject("design").optJSONArray("pages").length();
        choose((profile+n+offset)%n);
    }
    TextView headline;
    Button up;
    LinearLayout audioCard;
    Panel dashboard=new Panel(this);
    TextView status,pageIndex,volume;
    HorizontalScrollView pageStrip;
    final Prism.Readout[] meters=new Prism.Readout[3];
    Button work,writing,auto;
    SeekBar slider;
    Dial dial;
    Camera camera;
    Link link,fileTarget;
    final java.util.Set<String> readAlerts=new java.util.HashSet<>();
    final java.util.Map<String,Integer> lastVolume=new java.util.HashMap<>();
    Discovery discovery;
    int retries=0;
    long retryAt=0;
    void stopSearch(){if(discovery!=null){discovery.stop();discovery=null;}}
    JSONObject state;
    boolean busy,visible,automatic,tracking,scanning;
    int profile,revision=-1,shown=-1;
    int dialColor=0xffcffb78,lime=0xff65f3de,ink=0xff090f1d,panel=0xff1a263e;
    int dp(int v){return Math.round(v*getResources().getDisplayMetrics().density);}
    LinearLayout box(int orientation){
        LinearLayout l=new LinearLayout(this);l.setOrientation(orientation);l.setGravity(Gravity.CENTER);return l;
    }
    LinearLayout row(){LinearLayout l=box(0);root.addView(l,-1,-2);return l;}
    void add(LinearLayout parent,View view,int weight,int height){
        LinearLayout.LayoutParams p=new LinearLayout.LayoutParams(0,dp(height),weight);
        p.setMargins(dp(4),dp(4),dp(4),dp(4));parent.addView(view,p);
    }
    TextView text(String s,int size){
        TextView t=new TextView(this);t.setText(s);t.setTextSize(size);t.setTextColor(Color.WHITE);
        t.setGravity(Gravity.CENTER);t.setPadding(0,dp(10),0,dp(10));return t;
    }
    GradientDrawable surfaceColor(int color,int radius){
        GradientDrawable bg=new GradientDrawable();
        bg.setCornerRadius(dp(radius));bg.setColor(color);bg.setStroke(dp(1),0x20ffffff);
        return bg;
    }
    TextView section(String title){
        TextView label=text(title,12);label.setLetterSpacing(.12f);label.setTextColor(lime);
        label.setTypeface(Typeface.DEFAULT_BOLD);label.setGravity(Gravity.START);return label;
    }
    LinearLayout connectCard(String title){
        LinearLayout card=box(1);
        LinearLayout.LayoutParams lp=new LinearLayout.LayoutParams(-1,-2);
        lp.setMargins(dp(4),dp(8),dp(4),dp(8));root.addView(card,lp);
        card.setBackground(surfaceColor(0xff181e2b,22));
        card.setPadding(dp(18),dp(10),dp(18),dp(18));
        card.addView(section(title),-1,-2);return card;
    }
    void paint(Button b,int color){
        GradientDrawable fill=surfaceColor(color,14);
        fill.setOrientation(GradientDrawable.Orientation.TL_BR);
        if(color==panel)fill.setColors(new int[]{0xff20334e,0xff151e33});
        if(color==lime)fill.setColors(new int[]{0xff78fbd3,0xff5bd9f8});
        b.setBackground(fill);
        b.setTextColor(Color.luminance(color)>.42?ink:Color.WHITE);
    }
    Button button(String s,Runnable fn){
        Button b=new Button(this);b.setText(s);b.setAllCaps(false);b.setTextSize(14);b.setPadding(dp(4),dp(2),dp(4),dp(2));
        b.setTypeface(Typeface.create("sans-serif-medium",Typeface.NORMAL));
        b.setLetterSpacing(0);b.setMinHeight(dp(48));
        b.setForeground(new android.graphics.drawable.RippleDrawable(
            android.content.res.ColorStateList.valueOf(0x35ffffff),null,surfaceColor(Color.WHITE,14)));
        paint(b,panel);b.setOnClickListener(v->{Settings.feedback(this,v);fn.run();});return b;
    }
    void page(){
        root=box(1);root.setPadding(dp(12),dp(16),dp(12),dp(16));
        ScrollView scroll=new ScrollView(this);scroll.addView(root);scroll.setBackgroundColor(ink);
        scroll.setOnApplyWindowInsetsListener((v,i)->{
            v.setPadding(i.getSystemWindowInsetLeft(),i.getSystemWindowInsetTop(),i.getSystemWindowInsetRight(),i.getSystemWindowInsetBottom());return i;
        });
        floating=null;surface=new FrameLayout(this);surface.addView(scroll,-1,-1);
        setContentView(surface);
    }
    public void onCreate(Bundle b){
        super.onCreate(b);sounds.load(this,false);
        if("app.pulsedeck.control.SWITCH".equals(getIntent().getAction())){
            if(MonitorService.running&&MonitorService.connection!=null)showController(MonitorService.connection);
            else home("Choose a PC or pair a new one.");
            Computers.show(this);return;
        }
        pendingPage=getIntent().getIntExtra("page",-1);
        if(MonitorService.running&&MonitorService.connection!=null){
            showController(MonitorService.connection);return;
        }
        String saved=Identity.prefs(this).getString("computer","");
        if(!saved.isEmpty())connect(saved);else {home("Scan the private QR in Pulse Studio → Pair phone.");Features.setup(this);}
    }
    int pendingPage=-1;
    protected void onNewIntent(android.content.Intent intent){
        super.onNewIntent(intent);
        if("app.pulsedeck.control.SWITCH".equals(intent.getAction())){Computers.show(this);return;}
        int p=intent.getIntExtra("page",-1);
        if(p==0||p==1){if(state!=null)choose(p);else pendingPage=p;}
    }
    void home(String msg){
        trail.clear();stage=false;Console.screen(this,false);
        if(link!=null){Settings.stop(this);pendingPage=-1;}stopSearch();retries=0;retryAt=0;stopCamera();dashboard.clear();dashboard=new Panel(this);revision=-1;link=null;busy=false;tracking=false;state=null;shown=-1;profile=0;automatic=false;page();
        LinearLayout hero=new Prism.Ribbon(this);
        ImageView mark=new ImageView(this);mark.setImageResource(R.drawable.icon);
        hero.addView(mark,dp(40),dp(40));
        TextView logo=text("  Pulse Deck",27);logo.setTypeface(Typeface.DEFAULT_BOLD);hero.addView(logo);
        LinearLayout wifi=connectCard("WI-FI   /   PAIR A PC");
        TextView guide=text(msg,16);guide.setGravity(Gravity.START);guide.setLineSpacing(dp(3),1);
        guide.setPadding(0,0,0,dp(18));wifi.addView(guide,-1,-2);
        Button scan=button("Scan QR code",this::scan);paint(scan,lime);wifi.addView(scan,-1,dp(56));
        String stored=Identity.prefs(this).getString("computer","");
        if(!stored.isEmpty()){
            LinearLayout saved=row();
            add(saved,button("Reconnect saved PC",()->connect(stored)),3,56);
            add(saved,button("Saved PCs · "+Computers.saved(this).size(),()->Computers.show(this)),2,56);
        }
        discovery=new Discovery(this);
        if(visible)discovery.begin();
        LinearLayout usb=connectCard("USB   /   DIRECT CABLE");
        TextView hint=text("Run USB.cmd on your PC, then enter the code.",15);
        hint.setGravity(Gravity.START);hint.setPadding(0,0,0,dp(6));usb.addView(hint,-1,-2);
        EditText input=new EditText(this);input.setHint("8-character PC code");input.setSingleLine();
        input.setTextSize(17);input.setTextColor(Color.WHITE);input.setHintTextColor(0xffaab6cc);
        input.setBackground(surfaceColor(ink,12));input.setPadding(dp(14),0,dp(14),0);
        LinearLayout.LayoutParams field=new LinearLayout.LayoutParams(-1,dp(54));
        field.setMargins(0,dp(6),0,dp(12));usb.addView(input,field);
        usb.addView(button("Connect by cable",()->connect(new JSONArray().put("http://127.0.0.1:8766").put(input.getText().toString().trim()).put("").toString())),-1,dp(56));
        Button updatesButton=button("Check for Updates",()->updates.check(true));
        paint(updatesButton,ink);updatesButton.setTextColor(lime);root.addView(updatesButton,-1,dp(48));
    }
    void connect(String code){
        stopSearch();try{link=new Link(code);}catch(Exception e){home("Invalid code. Scan the QR from Pulse Studio.");return;}
        showController(link);
    }
    long totalMs,peakMs,samples,errors;
    void showController(Link current){
        totalMs=peakMs=samples=errors=0;
        renderWarning=false;readAlerts.clear();lastVolume.clear();fileTarget=null;link=current;afterEdit=-1;page();
        link.preferWifi=Identity.prefs(this).getBoolean(QuickDock.key(this)+".wifi",false);
        LinearLayout top=row();
        TextView brand=text("Pulse",15);
        android.graphics.drawable.Drawable mark=getDrawable(R.drawable.icon);
        mark.setBounds(0,0,dp(22),dp(22));brand.setCompoundDrawables(mark,null,null,null);
        brand.setContentDescription("Toggle floating controls");brand.setOnClickListener(v->QuickDock.show(this,floating==null));brand.setTypeface(Typeface.DEFAULT_BOLD);add(top,brand,2,52);add(top,button("Stage",()->stageMode(true)),2,46);
        status=text("Pairing…",13);status.setOnClickListener(v->{
            if(retries>0&&!busy){retryAt=0;run("state");}else Computers.show(this);
        });add(top,status,2,56);Button settings=button("⚙",()->Settings.show(this));
        settings.setTextSize(20);settings.setContentDescription("Settings");add(top,settings,1,48);

        LinearLayout context=new Prism.Ribbon(this);
        pageIndex=text("",12);pageIndex.setTypeface(Typeface.MONOSPACE);
        context.addView(pageIndex,dp(42),dp(48));
        up=button("← Back",()->goUp());add(context,up,2,44);up.setVisibility(View.GONE);
        headline=text("Connecting",22);headline.setGravity(Gravity.CENTER_VERTICAL);headline.setTypeface(Typeface.DEFAULT_BOLD);headline.setSingleLine();headline.setEllipsize(android.text.TextUtils.TruncateAt.END);
        headline.setPadding(dp(6),0,0,0);add(context,headline,5,48);
        context.addView(button("Present",()->new Presenter(this)),dp(84),dp(44));
        quick=row();Shortcuts.bar(this);
        LinearLayout nav=box(0);
        work=button("Work",()->choose(0));writing=button("Writing",()->choose(1));auto=button("Auto",()->{trail.clear();automatic=!automatic;refresh();});
        for(Button b:new Button[]{work,writing,auto}){
            LinearLayout.LayoutParams tab=new LinearLayout.LayoutParams(dp(90),dp(48));
            tab.setMargins(dp(4),dp(4),dp(4),dp(4));nav.addView(b,tab);
        }
        HorizontalScrollView strip=pageStrip=new HorizontalScrollView(this);
        more=box(0);nav.addView(more,-2,-2);strip.setFillViewport(true);strip.addView(nav);root.addView(strip,-1,-2);
        stageBar=row();stageBar.setVisibility(View.GONE);
        add(stageBar,button("‹",()->turn(-1)),1,42);
        stageName=text("",15);stageName.setTypeface(Typeface.DEFAULT_BOLD);add(stageBar,stageName,4,42);
        add(stageBar,button("›",()->turn(1)),1,42);
        add(stageBar,button("Exit",()->stageMode(false)),2,42);
        grid=new Board(this);root.addView(grid,-1,-2);
        audioCard=box(1);
        LinearLayout.LayoutParams lp=new LinearLayout.LayoutParams(-1,-2);lp.setMargins(dp(4),dp(14),dp(4),dp(4));
        root.addView(audioCard,lp);audioCard.setPadding(dp(10),dp(6),dp(10),dp(6));
        LinearLayout sound=box(0);audioCard.addView(sound,-1,-2);dial=new Dial();add(sound,dial,2,74);
        volume=text("—",18);volume.setTypeface(Typeface.DEFAULT_BOLD);add(sound,volume,2,56);
        add(sound,button("Mute",()->run("Mute")),2,50);add(sound,button("Mixer",this::mixer),2,50);
        slider=new SeekBar(this);slider.setMax(100);audioCard.addView(slider,-1,dp(46));slider.setOnSeekBarChangeListener(listener(null));
        LinearLayout readings=row();
        String[] labels={"CPU","RAM","GPU"};
        for(int i=0;i<3;i++){
            meters[i]=new Prism.Readout(this,labels[i],Prism.hues[i]);
            add(readings,meters[i],1,48);
        }
        run("state");
    }
    void disconnect(){
        Link old=link;home("Disconnected. Scan again to reconnect.");
        if(old!=null&&old.paired())worker.execute(()->{try{old.send("/logout","logout");}catch(Exception ignored){}});
    }
    boolean lowPower;
    boolean eco(){return Identity.prefs(this).getBoolean("eco",false)||lowPower;}
    void powerMode(){
        BatteryManager battery=getSystemService(BatteryManager.class);
        PowerManager power=getSystemService(PowerManager.class);
        boolean next=DeckMath.slow(false,Identity.prefs(this).getBoolean("autoPower",true),
                battery==null?-1:battery.getIntProperty(BatteryManager.BATTERY_PROPERTY_CAPACITY),
                battery!=null&&battery.isCharging(),power!=null&&power.isPowerSaveMode());
        if(next!=lowPower){lowPower=next;shown=-1;if(state!=null&&!tracking)refresh();}
    }
    void choose(int n){trail.clear();automatic=false;profile=n;refresh();}
    void enter(int n){
        if(n==profile)return;
        if(trail.size()>=24)trail.removeFirst();
        trail.addLast(profile);profile=n;automatic=false;refresh();
    }
    void goUp(){if(!trail.isEmpty()){profile=trail.removeLast();refresh();}}
    public void onBackPressed(){
        if(stage){stageMode(false);return;}
        if(kiosk){Console.screen(this,false);return;}
        if(!trail.isEmpty()){goUp();return;}
        super.onBackPressed();
    }
    public void onWindowFocusChanged(boolean focus){
        super.onWindowFocusChanged(focus);
        if(focus&&kiosk)Console.screen(this,true);
    }
    void run(String action){request("/run",action);}
    void request(String path,String action){
        if(link==null)return;
        if(retries>0&&(!action.equals("state")||SystemClock.elapsedRealtime()<retryAt)){
            if(!action.equals("state"))Toast.makeText(this,"Reconnecting · action not sent",Toast.LENGTH_SHORT).show();
            return;
        }
        if(busy){if(!action.equals("state"))Toast.makeText(this,"Busy · retry",Toast.LENGTH_SHORT).show();return;}
        busy=true;Link current=link;int lastRevision=revision;JSONObject previous=state;
        worker.execute(()->{
            try{
                JSONObject response=current.dashboard(path,action,lastRevision);
                if(response.optBoolean("compact")){
                    if(previous==null||response.getInt("revision")!=lastRevision)throw new java.io.IOException();
                    for(String name:new String[]{"design","layouts","actions"})response.put(name,previous.get(name));
                }
                long ms=current.latency;
                JSONObject media=lastRevision!=response.getInt("revision")?current.send("/assets","state"):null;
                ui.post(()->{if(current==link){
                    busy=false;retries=0;retryAt=0;
                    if(media!=null){
                        if(media.optInt("revision")!=response.optInt("revision")){run("state");return;}
                        dashboard.images=media.optJSONObject("assets");
                    }
                    samples++;totalMs+=ms;peakMs=Math.max(peakMs,ms);
                    if(state==null&&!"2.6.2".equals(response.optString("version")))
                        Toast.makeText(this,"PC and Android versions differ. Update both to the same release.",Toast.LENGTH_LONG).show();
                    state=response;dashboard.sample(response);refresh();
                    if(response.has("notice"))Toast.makeText(this,response.optString("notice"),Toast.LENGTH_LONG).show();
                }});
            }catch(Exception e){
                ui.post(()->{
                    if(current!=link)return;
                    busy=false;
                    if((state==null&&(current.device.isEmpty()||!(e instanceof java.io.IOException)||String.valueOf(e.getMessage()).startsWith("PC response")))||e instanceof javax.net.ssl.SSLHandshakeException||("PC response 401".equals(e.getMessage())&&(current.device.isEmpty()||action.equals("state")))){
                        home("Check the PC and pair again.");return;
                    }
                    if(e.getMessage()!=null&&e.getMessage().startsWith("PC response")){
                        retries=0;retryAt=0;
                        Toast.makeText(this,"PC rejected request",Toast.LENGTH_SHORT).show();return;
                    }
                    errors++;retries++;
                    retryAt=SystemClock.elapsedRealtime()+DeckMath.delay(retries);
                    status.setText("Tap to retry · "+current.route());
                    connectionBadge(true);
                    stageName.setText("Reconnecting · "+retries);
                    if(!action.equals("state"))Toast.makeText(this,"Connection lost · check PC before retrying",Toast.LENGTH_LONG).show();
                    if(visible){ui.removeCallbacks(poll);ui.postDelayed(poll,DeckMath.delay(retries));}
                });
            }
        });
    }
    void theme(View v,boolean light){
        if(v instanceof TextView && !(v instanceof Button))((TextView)v).setTextColor(light?ink:Color.WHITE);
        if(v instanceof ViewGroup){
            ViewGroup group=(ViewGroup)v;
            for(int i=0;i<group.getChildCount();i++)theme(group.getChildAt(i),light);
        }
    }
    public void onConfigurationChanged(android.content.res.Configuration config){
        super.onConfigurationChanged(config);
        LayoutPrefs.apply(this);refresh();
        if(grid!=null)grid.requestLayout();
        if(floating!=null)surface.post(()->{if(floating!=null)QuickDock.show(this,true);});
    }
    void refresh(){
        if(state==null)return;
        try{
            status.setText((state.optBoolean("demo")?"Demo":link.route())+" · "+Board.battery(this));
            boolean localPage=pendingPage>=0||afterEdit>=0;
            if(revision==-1&&!renderWarning&&pendingPage==-1){LayoutPrefs.apply(this);QuickDock.startup(this);}
            if(afterEdit>=0&&state.optInt("revision")!=revision){profile=afterEdit;afterEdit=-1;trail.clear();}
            if(pendingPage==0||pendingPage==1){profile=pendingPage;automatic=false;pendingPage=-1;}
            if(automatic){
                if(!state.isNull("autoProfile"))profile=state.getInt("autoProfile");
                else if(Identity.prefs(this).getBoolean("autoHome",false))profile=0;
            }
            JSONObject design=state.getJSONObject("design");
            JSONArray pages=design.getJSONArray("pages");
            int sent=studioPage.take(state.optString("studioEvent",""),state.optInt("studioPage",-1),
                pages.length(),automatic||localPage);
            if(sent>=0){profile=sent;trail.clear();}
            if(profile>=pages.length())profile=0;
            int accent=Color.parseColor(design.getString("accent"));
            if(revision!=state.getInt("revision"))trail.clear();
            up.setVisibility(trail.isEmpty()?View.GONE:View.VISIBLE);
            headline.setText(pages.getString(profile));
            pageIndex.setText((profile+1)+"/"+pages.length());
            String context=automatic?" · "+state.optString("autoReason","Auto"):"";
            headline.setContentDescription(pages.getString(profile)+context);
            stageName.setText(pages.getString(profile)+context+"   ·   "+(profile+1)+"/"+pages.length()+"   ·   "+link.route());
            if(dialColor!=accent||shown!=profile||auto.isSelected()!=automatic||revision!=state.getInt("revision")){
                dialColor=accent;auto.setSelected(automatic);paint(work,profile==0?accent:panel);paint(writing,profile==1?accent:panel);paint(auto,automatic?accent:panel);
            }
            if(shown!=profile||revision!=state.getInt("revision")){
                grid.removeAllViews();
                dashboard.start(design,pages);
                JSONArray items=state.getJSONArray("layouts").getJSONArray(profile);
                JSONArray styles=design.getJSONArray("tiles").getJSONArray(profile);
                boolean light="Light".equals(design.optString("theme"));
                theme(root,light);
                pageIndex.setTextColor(lime);headline.setTextColor(Color.WHITE);
                for(Prism.Readout readout:meters)readout.setTextColor(Color.WHITE);
                final View current=profile==0?work:profile==1?writing:more.getChildAt(profile-2);
                if(current!=null&&!stage)current.post(()->{
                    if(!current.isAttachedToWindow())return;
                    Rect bounds=new Rect();
                    current.getDrawingRect(bounds);
                    pageStrip.offsetDescendantRectToMyCoords(current,bounds);
                    int x=Math.max(0,bounds.centerX()-pageStrip.getWidth()/2);
                    if(motion())pageStrip.smoothScrollTo(x,0);else pageStrip.scrollTo(x,0);
                });
                GradientDrawable audio=surfaceColor(light?0xf5f1f5fa:0xed181e2b,20);
                if(!light)audio.setColors(new int[]{0xfa192942,0xf611192c});
                audioCard.setBackground(audio);
                android.content.res.ColorStateList tint=android.content.res.ColorStateList.valueOf(dialColor);
                slider.setProgressTintList(tint);slider.setThumbTintList(tint);
                slider.setContentDescription("Master volume");
                slider.setProgressTintList(android.content.res.ColorStateList.valueOf(accent));
                slider.setThumbTintList(android.content.res.ColorStateList.valueOf(accent));
                if(shown!=profile){
                    int direction=shown<0?0:Integer.compare(profile,shown);
                    reveal(grid,direction);
                    reveal(stage?stageName:headline,direction);
                }
                for(int i=0;i<items.length();i++){
                    JSONObject t=styles.getJSONObject(i);
                    int before=dashboard.meters.size();
                    View v;
                    try{
                        v=java.util.Arrays.asList("App audio","Fader","Master dial").contains(t.optString("kind"))?new Board.Knob(this,t):dashboard.build(t,items.getString(i),pages);
                    }catch(Exception error){
                        dashboard.meters.subList(before,dashboard.meters.size()).clear();
                        v=text("Widget unavailable",13);
                        android.util.Log.w("PulseDeck","Unable to render tile "+i,error);
                    }
                    v.setTag(t.getJSONArray("rect"));grid.addView(v);
                }
                shown=profile;revision=state.getInt("revision");
            }
            connectionBadge(false);
            for(Runnable update:dashboard.meters){
                try{update.run();}
                catch(RuntimeException error){android.util.Log.w("PulseDeck","Widget reading unavailable",error);}
            }
            if(!tracking){
                int level=state.optInt("volume",0);slider.setProgress(level,motion());dial.move(level);
                volume.setText(state.isNull("volume")?"—":state.optBoolean("muted")?"Muted":level+"%");
            }
            JSONObject m=state.getJSONObject("metrics");
            meters[0].update(m.optInt("cpu",-1));
            meters[1].update(m.optInt("ram",-1));
            meters[2].update(m.optInt("gpu",-1));
            renderWarning=false;
        }catch(Exception e){
            // A failed view update is independent of pairing. Retry with a full snapshot.
            shown=-1;revision=-1;
            if(!renderWarning){
                android.util.Log.w("PulseDeck","Dashboard render failed",e);
                Toast.makeText(this,"Refreshing dashboard…",Toast.LENGTH_SHORT).show();
                renderWarning=true;
            }
        }
    }
    SeekBar.OnSeekBarChangeListener listener(String name){
        return new SeekBar.OnSeekBarChangeListener(){
            public void onStartTrackingTouch(SeekBar s){tracking=true;}
            public void onProgressChanged(SeekBar s,int n,boolean user){
                if(name==null&&user){dial.stop();dial.level=n;dial.invalidate();volume.setText(n+"%");}
            }
            public void onStopTrackingTouch(SeekBar s){
                tracking=false;
                if(name==null)run("volume="+s.getProgress());
                else try{request("/mixer",new JSONObject().put("name",name).put("value",s.getProgress()).toString());}catch(JSONException ignored){}
            }
        };
    }
    void mixer(){
        if(state==null)return;
        LinearLayout list=box(1);ScrollView view=new ScrollView(this);view.addView(list);
        JSONObject apps=state.optJSONObject("mixer");
        if(apps.length()==0)list.addView(text("Start PC audio to see active apps.",14));
        java.util.List<String> active=new java.util.ArrayList<>();
        apps.keys().forEachRemaining(active::add);
        String prefix="mix23."+link.hash+".";
        active.sort(java.util.Comparator.<String>comparingInt(n->Identity.prefs(this).getBoolean(prefix+n,false)?0:1).thenComparing(String.CASE_INSENSITIVE_ORDER));
        for(String name:active){
            SeekBar bar=new SeekBar(this);
            TextView title=text(name+"   "+apps.optInt(name)+"%",15);list.addView(title);
            bar.setProgress(apps.optInt(name));bar.setOnSeekBarChangeListener(new SeekBar.OnSeekBarChangeListener(){
                public void onStartTrackingTouch(SeekBar v){tracking=true;}
                public void onProgressChanged(SeekBar v,int n,boolean user){title.setText(name+"   "+n+"%");}
                public void onStopTrackingTouch(SeekBar v){listener(name).onStopTrackingTouch(v);}
            });list.addView(bar,-1,dp(44));
            LinearLayout presets=box(0);
            for(int level:new int[]{0,25,50,75,100}){
                add(presets,button(level==0?"Silent":level+"%",()->{
                    if(busy||retries>0)return;
                    bar.setProgress(level);listener(name).onStopTrackingTouch(bar);
                }),1,44);
            }
            list.addView(presets);
            LinearLayout extras=box(0);
            CheckBox pin=new CheckBox(this);pin.setText("Pin first");pin.setChecked(Identity.prefs(this).getBoolean(prefix+name,false));
            pin.setOnCheckedChangeListener((v,on)->Identity.prefs(this).edit().putBoolean(prefix+name,on).apply());
            add(extras,pin,1,48);
            add(extras,button("Mute / restore",()->{
                if(busy||retries>0)return;
                int current=bar.getProgress();
                if(current>0)lastVolume.put(name,current);
                if(!lastVolume.containsKey(name)){Share.note(this,"Set a level first");return;}
                bar.setProgress(current>0?0:lastVolume.get(name));listener(name).onStopTrackingTouch(bar);
            }),2,48);
            list.addView(extras);
        }
        new AlertDialog.Builder(this).setTitle("App mixer").setView(view).setPositiveButton("Done",null).show();
    }
    class Dial extends View{
        int level,goal=-1;
        android.animation.ValueAnimator anim;
        void stop(){if(anim!=null)anim.cancel();goal=-1;}
        void move(int n){
            if(goal==n)return;
            stop();goal=n;
            if(!motion()||level==n){level=n;invalidate();return;}
            anim=android.animation.ValueAnimator.ofInt(level,n);anim.setDuration(200);
            anim.addUpdateListener(a->{level=(int)a.getAnimatedValue();invalidate();});anim.start();
        }
        Paint p=new Paint(Paint.ANTI_ALIAS_FLAG);
        Dial(){super(Main.this);setContentDescription("Master volume");}
        protected void onDraw(Canvas c){
            float x=getWidth()/2f,y=getHeight()/2f,r=Math.min(x,y)-dp(7);
            p.setStyle(Paint.Style.STROKE);p.setStrokeCap(Paint.Cap.ROUND);
            p.setStrokeWidth(dp(1));
            c.save();c.rotate(135,x,y);
            for(int i=0;i<=20;i++){
                p.setColor(i*5<=level?dialColor:0xff69798e);
                c.drawLine(x+r-dp(6),y,x+r-dp(i%5==0?11:8),y,p);
                c.rotate(13.5f,x,y);
            }
            c.restore();p.setStrokeWidth(dp(5));
            p.setColor(0xff44464b);c.drawArc(x-r,y-r,x+r,y+r,135,270,false,p);
            p.setColor(dialColor);c.drawArc(x-r,y-r,x+r,y+r,135,level*2.7f,false,p);
        }
        public boolean onTouchEvent(MotionEvent e){
            getParent().requestDisallowInterceptTouchEvent(true);stop();tracking=true;
            double a=(Math.toDegrees(Math.atan2(e.getY()-getHeight()/2f,e.getX()-getWidth()/2f))+225)%360;
            level=a>315?0:Math.min(100,(int)Math.round(a/2.7));invalidate();volume.setText(level+"%");slider.setProgress(level);
            if(e.getAction()==1){tracking=false;run("volume="+level);}
            if(e.getAction()==3)tracking=false;
            return true;
        }
    }
    void scan(){
        stopSearch();
        if(checkSelfPermission("android.permission.CAMERA")!=0){requestPermissions(new String[]{"android.permission.CAMERA"},1);return;}
        page();root.addView(text("Point at the QR in Studio",19));
        SurfaceView preview=new SurfaceView(this);root.addView(preview,-1,dp(380));
        root.addView(button("Cancel",()->home("Choose a connection.")),-1,dp(56));
        preview.getHolder().addCallback(new SurfaceHolder.Callback(){
            public void surfaceCreated(SurfaceHolder h){
                try{
                    camera=Camera.open();Camera.Parameters params=camera.getParameters();
                    if(params.getSupportedFocusModes().contains("continuous-picture"))params.setFocusMode("continuous-picture");
                    camera.setParameters(params);camera.setDisplayOrientation(90);
                    camera.setPreviewDisplay(h);camera.startPreview();camera.setPreviewCallback(Main.this::frame);
                }catch(Exception e){home("Camera unavailable. Check camera permission.");}
            }
            public void surfaceChanged(SurfaceHolder h,int f,int w,int height){}
            public void surfaceDestroyed(SurfaceHolder h){stopCamera();}
        });
    }
    void frame(byte[] data,Camera source){
        if(scanning||source!=camera||data==null)return;
        scanning=true;Camera.Size size=source.getParameters().getPreviewSize();
        worker.execute(()->{
            try{
                PlanarYUVLuminanceSource y=new PlanarYUVLuminanceSource(data,size.width,size.height,0,0,size.width,size.height,false);
                String code=new QRCodeReader().decode(new BinaryBitmap(new HybridBinarizer(y))).getText();
                ui.post(()->{if(camera==source){stopCamera();connect(code);}});
            }catch(Exception ignored){}finally{ui.post(()->scanning=false);}
        });
    }
    void stopCamera(){if(camera!=null){camera.setPreviewCallback(null);camera.stopPreview();camera.release();camera=null;}}
    protected void onActivityResult(int code,int result,android.content.Intent data){
        super.onActivityResult(code,result,data);
        if(code==74){updates.save(result==RESULT_OK&&data!=null?data.getData():null);return;}
        if(code==73){Share.selected(this,result==RESULT_OK&&data!=null?data.getData():null);return;}
        if(code==72&&result==RESULT_OK&&data!=null&&data.getData()!=null)sounds.importClip(this,data.getData());
    }
    public void onRequestPermissionsResult(int id,String[] permissions,int[] results){
        if(id==26){Share.note(this,"If Bluetooth is allowed, tap Start beacon again.");return;}
        if(id==2){if(results.length>0&&results[0]==0)Settings.start(this);return;}
        if(results.length>0&&results[0]==0)scan();else home("Camera permission is needed for QR pairing.");
    }
    Runnable poll=new Runnable(){public void run(){if(visible){
        if(link!=null&&!busy&&!tracking){powerMode();Main.this.run("state");}
        ui.postDelayed(this,retries>0?Math.max(600,retryAt-SystemClock.elapsedRealtime()):link==null||eco()?5000:1800);
    }}};
    protected void onResume(){super.onResume();visible=true;updates.start();if(retries>0)retryAt=0;ui.removeCallbacks(poll);for(android.graphics.drawable.AnimatedImageDrawable a:dashboard.running)if(motion())a.start();if(discovery!=null&&!discovery.active)discovery.begin();ui.post(poll);}
    protected void onPause(){updates.pause();visible=false;for(android.graphics.drawable.AnimatedImageDrawable a:dashboard.running)a.stop();if(discovery!=null)discovery.stop();ui.removeCallbacks(poll);if(camera!=null)home("Scan again when ready.");super.onPause();}
    protected void onDestroy(){updates.close();sounds.release();stopSearch();dashboard.clear();stopCamera();link=null;worker.shutdown();super.onDestroy();}
}
