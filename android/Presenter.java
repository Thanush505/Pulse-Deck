package app.pulsedeck.control;
import android.app.*;
import android.graphics.*;
import android.widget.*;
import android.view.*;
import android.util.Base64;
import org.json.*;

final class Presenter {
    final Main host;
    final Link pc;
    final ImageView frame;
    final TextView status;
    final AlertDialog dialog;
    boolean reading=false;
    Presenter(Main h){
        host=h;pc=h.link;
        LinearLayout box=h.box(1),nav=h.box(0),tools=h.box(0);
        ScrollView view=new ScrollView(h);view.addView(box);
        frame=new ImageView(h);frame.setBackgroundColor(0xff101114);
        frame.setScaleType(ImageView.ScaleType.FIT_CENTER);
        box.addView(frame,-1,h.dp(Math.min(270,Math.max(116,h.getResources().getConfiguration().screenHeightDp-310))));
        status=h.text("Share a window in Studio → Devices",13);box.addView(status);
        h.add(nav,h.button("← Previous",()->command("previous")),1,68);
        Button next=h.button("Next →",()->command("next"));h.paint(next,h.lime);h.add(nav,next,1,68);box.addView(nav);
        String[] labels={"Start","From here","Black","End"};
        int i=0;
        for(String action:new String[]{"start","current","blank","end"}){
            h.add(tools,h.button(labels[i++],()->command(action)),1,52);
        }
        box.addView(tools);box.addView(h.text("Focus your slide show on Windows before sending keys.",12));
        dialog=new AlertDialog.Builder(h).setTitle("Presenter").setView(view).setPositiveButton("Done",null).create();
        dialog.setOnDismissListener(d->{h.ui.removeCallbacks(update);frame.setImageDrawable(null);});
        dialog.show();h.ui.post(update);
    }
    boolean active(){return dialog.isShowing()&&host.visible&&host.link==pc;}
    void command(String action){
        if(!active())return;
        host.worker.execute(()->{
            try{pc.send("/slides",action);}
            catch(Exception error){host.ui.post(()->Toast.makeText(host,"Command unconfirmed",Toast.LENGTH_SHORT).show());}
        });
    }
    final Runnable update=new Runnable(){public void run(){
        if(!active()){dialog.dismiss();return;}
        if(!pc.secure()||pc.device.isEmpty()){
            status.setText("Trusted pairing needed for preview");return;
        }
        if(reading)return;
        reading=true;
        host.worker.execute(()->{
            Bitmap image=null;
            try{
                String encoded=pc.send("/preview","state").optString("frame");
                if(!encoded.isEmpty()){
                    byte[] bytes=Base64.decode(encoded,Base64.DEFAULT);
                    image=BitmapFactory.decodeByteArray(bytes,0,bytes.length);
                }
            }catch(Exception ignored){}
            Bitmap result=image;
            host.ui.post(()->{
                reading=false;
                if(!active()){dialog.dismiss();return;}
                frame.setImageBitmap(result);
                status.setText(result==null?"Share a window in Studio → Devices":"Live preview · "+pc.route());
                host.ui.postDelayed(update,result==null||host.eco()?1800:520);
            });
        });
    }};
}
