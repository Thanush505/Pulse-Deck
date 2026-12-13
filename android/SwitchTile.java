package app.pulsedeck.control;
import android.app.PendingIntent;
import android.service.quicksettings.TileService;
import android.content.Intent;
import android.os.Build;

public class SwitchTile extends TileService {
    public void onClick(){
        unlockAndRun(()->{
            Intent i=new Intent(this,Main.class).setAction("app.pulsedeck.control.SWITCH")
                .addFlags(Intent.FLAG_ACTIVITY_NEW_TASK|Intent.FLAG_ACTIVITY_CLEAR_TOP|Intent.FLAG_ACTIVITY_SINGLE_TOP);
            if(Build.VERSION.SDK_INT>=34)startActivityAndCollapse(PendingIntent.getActivity(this,91,i,
                PendingIntent.FLAG_IMMUTABLE|PendingIntent.FLAG_UPDATE_CURRENT));
            else startActivityAndCollapse(i);
        });
    }
}
