package app.pulsedeck.control;
import android.appwidget.*;
import android.content.*;
import android.app.PendingIntent;
import android.widget.RemoteViews;
public class DeckWidget extends AppWidgetProvider {
    public void onUpdate(Context c,AppWidgetManager manager,int[] ids){
        RemoteViews v=new RemoteViews(c.getPackageName(),R.layout.deck_widget);
        for(int i=0;i<2;i++){
            Intent launch=new Intent(c,Main.class).putExtra("page",i).addFlags(Intent.FLAG_ACTIVITY_CLEAR_TOP);
            v.setOnClickPendingIntent(i==0?R.id.work:R.id.writing,PendingIntent.getActivity(c,i,launch,PendingIntent.FLAG_IMMUTABLE|PendingIntent.FLAG_UPDATE_CURRENT));
        }
        manager.updateAppWidget(ids,v);
    }
}
