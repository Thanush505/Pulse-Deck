package app.pulsedeck.control;
import android.app.*;
import android.widget.*;
import android.view.*;
import android.content.*;
import android.os.*;
import org.json.*;

final class Settings {
    static void feedback(Main host,View v){
        host.sounds.play(host);
        int level=Identity.prefs(host).getInt("haptic",1);
        if(level>0)v.performHapticFeedback(level==1?HapticFeedbackConstants.CLOCK_TICK:HapticFeedbackConstants.LONG_PRESS);
    }
    static void stop(Main h){
        h.stopService(new Intent(h,MonitorService.class));
        MonitorService.connection=null;
    }
    static void start(Main h){
        if(h.link==null||!h.link.paired())return;
        if(Build.VERSION.SDK_INT>=33&&h.checkSelfPermission("android.permission.POST_NOTIFICATIONS")!=0){
            h.requestPermissions(new String[]{"android.permission.POST_NOTIFICATIONS"},2);return;
        }
        try{
            MonitorService.connection=h.link;
            h.startForegroundService(new Intent(h,MonitorService.class));
        }catch(Exception e){
            MonitorService.connection=null;
            Toast.makeText(h,"Monitor unavailable on this device",Toast.LENGTH_LONG).show();
        }
    }
    static void show(Main h){
        Link link=h.link;
        if(link==null)return;
        LinearLayout box=h.box(1);ScrollView view=new ScrollView(h);view.addView(box);
        String version=h.state==null?"…":h.state.optString("version","older");
        box.addView(h.text(link.route()+" · "+link.latency+" ms · "+(link.secure()?"TLS pinned":"Local bridge")+
            "\n"+(h.automatic&&h.state!=null?"Auto · "+h.state.optString("autoReason","")+"\n":"")+link.active+"\nAndroid 2.6.2 · PC "+version+"\nRetries "+h.retries+
            "\nDashboard · "+h.samples+" responses · "+h.errors+" retries"+
            (h.samples>0?"\nMean "+h.totalMs/h.samples+" ms · Peak "+h.peakMs+" ms":""),14));
        LinearLayout tools=h.box(0);box.addView(tools,-1,-2);
        h.add(tools,h.button("Apps",()->Desk.apps(h)),1,48);
        h.add(tools,h.button("Timer",()->Desk.watch(h,true)),1,48);
        h.add(tools,h.button("Stats",()->Desk.watch(h,false)),1,48);
        box.addView(h.button("Send file to PC",()->Share.pick(h)),-1,h.dp(52));
        box.addView(h.section("SMART TOOLS"));
        box.addView(h.text("Allow each device in Studio → Smart tools → Permissions.",14));
        box.addView(h.button("Workspaces",()->Smart.work(h,"","list")),-1,h.dp(52));
        box.addView(h.button("Shared clipboard",()->Smart.clips(h)),-1,h.dp(52));
        box.addView(h.button("Virtual keyboard",()->InputDeck.open(h,0)),-1,h.dp(52));
        box.addView(h.button("Touchpad",()->InputDeck.open(h,6)),-1,h.dp(52));
        box.addView(h.button("Proximity Lock",()->Smart.lock(h)),-1,h.dp(52));
        box.addView(h.button("Keyboard & clipboard · legacy",()->Shortcuts.legacy(h)),-1,h.dp(52));
        box.addView(h.button("Classic touchpad",()->Touchpad.legacy(h)),-1,h.dp(52));
        box.addView(h.button("Notification center",()->Features.alerts(h)),-1,h.dp(52));
        box.addView(h.button("Virtual desktops",()->Insights.desktops(h)),-1,h.dp(52));
        box.addView(h.button("Performance history",()->Insights.show(h,"CPU")),-1,h.dp(52));
        box.addView(h.button("Check for Updates",()->h.updates.check(true)),-1,h.dp(52));
        box.addView(h.button("Startup & connection",()->QuickDock.setup(h)),-1,h.dp(52));
        box.addView(h.button("Arrange current page",()->Arrange.open(h)),-1,h.dp(52));
        CheckBox fallback=new CheckBox(h);fallback.setText("Auto · return to Work for unmatched apps");
        fallback.setChecked(Identity.prefs(h).getBoolean("autoHome",false));
        fallback.setOnCheckedChangeListener((v,on)->{Identity.prefs(h).edit().putBoolean("autoHome",on).apply();h.refresh();});
        box.addView(fallback);
        CheckBox adaptive=new CheckBox(h);adaptive.setText("Adaptive refresh · slow at 20% unplugged or in power saver");
        adaptive.setChecked(Identity.prefs(h).getBoolean("autoPower",true));
        adaptive.setOnCheckedChangeListener((v,on)->{Identity.prefs(h).edit().putBoolean("autoPower",on).apply();h.powerMode();});
        box.addView(adaptive);
        CheckBox eco=new CheckBox(h);eco.setText("Battery saver · refresh every 5 seconds");
        eco.setChecked(Identity.prefs(h).getBoolean("eco",false));
        eco.setOnCheckedChangeListener((v,on)->{Identity.prefs(h).edit().putBoolean("eco",on).apply();h.shown=-1;h.refresh();});
        box.addView(eco);
        CheckBox reduced=new CheckBox(h);reduced.setText("Reduce motion");
        reduced.setChecked(Identity.prefs(h).getBoolean("reduceMotion",false));
        reduced.setOnCheckedChangeListener((v,on)->{
            Identity.prefs(h).edit().putBoolean("reduceMotion",on).apply();
            h.shown=-1;h.refresh();
        });
        box.addView(reduced);
        CheckBox fullscreen=new CheckBox(h);fullscreen.setText("Full screen · keep awake until exit");
        fullscreen.setChecked(h.kiosk);
        fullscreen.setOnCheckedChangeListener((v,on)->Console.screen(h,on));box.addView(fullscreen);
        box.addView(h.button("Navigation shortcuts",()->Shortcuts.configure(h)),-1,h.dp(52));
        box.addView(h.button("Rotation & gestures",()->LayoutPrefs.show(h)),-1,h.dp(52));
        Sounds.choices(h,box);
        box.addView(h.text("Tap feedback",14));
        RadioGroup choices=new RadioGroup(h);choices.setOrientation(LinearLayout.HORIZONTAL);
        for(int i=0;i<3;i++){
            RadioButton b=new RadioButton(h);b.setId(View.generateViewId());
            b.setText(new String[]{"Off","Light","Firm"}[i]);choices.addView(b);
            if(Identity.prefs(h).getInt("haptic",1)==i)b.setChecked(true);
        }
        choices.setOnCheckedChangeListener((g,id)->{
            Identity.prefs(h).edit().putInt("haptic",g.indexOfChild(g.findViewById(id))).apply();
            feedback(h,g);
        });box.addView(choices);
        AlertDialog dialog=new AlertDialog.Builder(h).setTitle("Connection").setView(view).setPositiveButton("Done",null).create();
        LinearLayout editor=h.box(0);box.addView(editor,-1,-2);
        h.add(editor,h.button("New page",()->{dialog.dismiss();Composer.open(h,true);}),1,50);
        h.add(editor,h.button("Edit tiles",()->{dialog.dismiss();Composer.open(h,false);}),1,50);
        box.addView(h.button("Toggle floating controls",()->{dialog.dismiss();QuickDock.show(h,h.floating==null);}),-1,h.dp(52));
        box.addView(h.button(MonitorService.running?"Stop background monitor":"Monitor in background",()->{
            if(MonitorService.running)stop(h);else start(h);dialog.dismiss();
        }),-1,h.dp(52));
        if(link.secure()&&link.device.isEmpty())box.addView(h.button("Request trusted pairing",()->{
            dialog.dismiss();
            h.worker.execute(()->{
                try{
                    String key=link.remember();
                    h.ui.post(()->{
                        if(h.link!=link||h.isFinishing())return;
                        Computers.remember(h,link.saved());
                        new AlertDialog.Builder(h).setTitle("Approve on your PC")
                            .setMessage("Open Studio → Devices. Confirm the ID below within two minutes.\n\n"+key.substring(0,16))
                            .setPositiveButton("OK",null).show();
                    });
                }catch(Exception e){h.ui.post(()->Toast.makeText(h,"Request failed. Check Devices in Studio.",Toast.LENGTH_LONG).show());}
            });
        }),-1,h.dp(52));
        if(!link.device.isEmpty())box.addView(h.text("Device ID · "+link.device.substring(0,16),14));
        box.addView(h.button("Switch PC",()->{dialog.dismiss();Computers.show(h);}),-1,h.dp(52));
        box.addView(h.button("Disconnect",()->{dialog.dismiss();h.disconnect();}),-1,h.dp(52));
        dialog.show();h.reveal(view,0);
    }
}
