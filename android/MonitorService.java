package app.pulsedeck.control;

import android.app.*;
import android.content.*;
import android.os.*;
import java.util.concurrent.*;

/** Visible, opt-in connection monitor. Never sends a desktop action. */
public class MonitorService extends Service {
    final Beacon beacon=new Beacon(this);
    volatile Link beaconLink;
    volatile String advertised="";
    void advertise(Link link,String next){
        beaconLink=next.isEmpty()?null:link;
        advertised=next;
        beacon.set(next);
    }
    static volatile Link connection;
    static volatile boolean running;
    private static final String CHANNEL="pulse_connection";
    final ScheduledExecutorService worker=Executors.newSingleThreadScheduledExecutor();
    public IBinder onBind(Intent i){return null;}
    Notification notice(String text){
        PendingIntent open=PendingIntent.getActivity(this,0,new Intent(this,Main.class)
            .addFlags(Intent.FLAG_ACTIVITY_SINGLE_TOP|Intent.FLAG_ACTIVITY_CLEAR_TOP),PendingIntent.FLAG_IMMUTABLE);
        PendingIntent stop=PendingIntent.getService(this,1,new Intent(this,MonitorService.class)
            .setAction("stop"),PendingIntent.FLAG_IMMUTABLE);
        return new Notification.Builder(this,CHANNEL).setSmallIcon(getApplicationInfo().icon)
            .setContentTitle("Pulse Deck").setContentText(text).setOngoing(true).setOnlyAlertOnce(true)
            .setContentIntent(open).addAction(new Notification.Action.Builder(null,"Stop monitor",stop).build()).build();
    }
    public int onStartCommand(Intent intent,int flags,int id){
        if(connection==null||intent==null||"stop".equals(intent.getAction())){stopSelf();return START_NOT_STICKY;}
        if(!running){
            NotificationManager nm=getSystemService(NotificationManager.class);
            nm.createNotificationChannel(new NotificationChannel(CHANNEL,"PC connection",NotificationManager.IMPORTANCE_LOW));
            startForeground(81,notice("Monitoring connection"));
            running=true;
            worker.scheduleWithFixedDelay(()->{
                Link current=connection;
                if(current==null){stopSelf();return;}
                String message;
                try{
                    current.send("/ping","state");
                    if(current==beaconLink){
                        String next=current.send("/smart",Smart.data("feature","lock","op","list").toString()).optString("beacon");
                        if(!next.equals(advertised))getMainExecutor().execute(()->{
                            if(running&&connection==current&&beaconLink==current)advertise(current,next);
                        });
                    }
                    message=current.route()+" · "+current.latency+" ms";
                }catch(Exception e){
                    if("PC response 403".equals(e.getMessage())&&current==beaconLink)
                        getMainExecutor().execute(()->advertise(null,""));
                    if("PC response 401".equals(e.getMessage())){stopSelf();return;}
                    message="Waiting for PC";
                }
                if(running)nm.notify(81,notice(message));
            },2,15,TimeUnit.SECONDS);
        }
        if(connection!=beaconLink&&beaconLink!=null)advertise(null,"");
        if(intent.hasExtra("beacon"))advertise(connection,intent.getStringExtra("beacon"));
        return START_NOT_STICKY;
    }
    public void onDestroy(){beacon.stop();running=false;connection=null;worker.shutdownNow();super.onDestroy();}
}
