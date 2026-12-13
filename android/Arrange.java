package app.pulsedeck.control;

import android.app.AlertDialog;
import android.content.ClipData;
import android.graphics.Color;
import android.view.*;
import android.widget.*;
import org.json.*;

final class Arrange {
    final Main h;
    final Link pc;
    final int revision,page;
    final JSONArray tiles,names;
    final Board board;
    final TextView hint;
    int[] order={0,1,2,3,4,5,6,7,8};
    int selected=-1;
    boolean pending;
    AlertDialog dialog;

    static void open(Main h){
        if(h.state==null||h.link==null||h.link.device.isEmpty()||!h.link.secure()){
            Toast.makeText(h,"Use a trusted Wi-Fi or Auto USB connection",Toast.LENGTH_LONG).show();return;
        }
        new Arrange(h);
    }

    Arrange(Main host){
        h=host;pc=h.link;revision=h.revision;page=h.profile;
        JSONObject design=h.state.optJSONObject("design");
        tiles=design.optJSONArray("tiles").optJSONArray(page);
        names=h.state.optJSONArray("layouts").optJSONArray(page);
        LinearLayout body=h.box(1);
        ScrollView scroll=new ScrollView(h);scroll.addView(body);
        hint=h.text("Hold and drag, or tap two tiles to swap positions.",14);body.addView(hint);
        board=new Board(h);body.addView(board,-1,-2);
        dialog=new AlertDialog.Builder(h).setTitle("Arrange · "+design.optJSONArray("pages").optString(page))
            .setView(scroll).setNegativeButton("Cancel",null).setNeutralButton("Reset",null).setPositiveButton("Save to PC",null).show();
        dialog.getButton(-3).setOnClickListener(v->{if(!pending){for(int i=0;i<9;i++)order[i]=i;selected=-1;draw();}});
        dialog.getButton(-1).setOnClickListener(v->save());
        draw();
    }
    void swap(int a,int b){
        if(pending)return;
        int tmp=order[a];order[a]=order[b];order[b]=tmp;selected=-1;draw();
    }
    void draw(){
        board.removeAllViews();
        for(int i=0;i<9;i++){
            final int n=i;
            JSONObject tile=tiles.optJSONObject(n);
            String title=tile.optString("label");
            if(title.isEmpty())title=tile.optString("kind").equals("Action")?names.optString(n):tile.optString("kind");
            Button b=h.button(title,()->{
                if(pending)return;
                if(selected>=0)swap(selected,n);else{selected=n;draw();}
            });
            h.paint(b,n==selected?h.dialColor:Color.parseColor(tile.optString("color")));
            b.setTag(tiles.optJSONObject(order[n]).optJSONArray("rect"));
            b.setOnLongClickListener(v->!pending&&v.startDragAndDrop(ClipData.newPlainText("tile",""),new View.DragShadowBuilder(v),v,0));
            b.setOnDragListener((v,e)->{
                if(!(e.getLocalState() instanceof Button)||((Button)e.getLocalState()).getParent()!=board)return false;
                if(e.getAction()==DragEvent.ACTION_DRAG_ENTERED)v.setAlpha(.55f);
                if(e.getAction()==DragEvent.ACTION_DRAG_EXITED||e.getAction()==DragEvent.ACTION_DRAG_ENDED)v.setAlpha(1);
                if(e.getAction()==DragEvent.ACTION_DROP){
                    int from=board.indexOfChild((View)e.getLocalState());
                    if(from>=0)board.post(()->swap(from,n));
                }
                return true;
            });
            board.addView(b);
        }
    }
    void save(){
        if(pending||pc!=h.link)return;
        pending=true;dialog.setCancelable(false);dialog.getButton(-2).setEnabled(false);
        hint.setText("Saving…");
        JSONArray positions=new JSONArray();for(int n:order)positions.put(n);
        h.worker.execute(()->{
            String note;
            try{
                pc.send("/arrange",new JSONObject().put("order",positions).put("page",page).put("revision",revision).toString());
                note="Page saved";
            }catch(Exception e){
                note="PC response 409".equals(e.getMessage())?"Page changed on PC. Reopen Arrange.":"Check the PC layout and trusted pairing before retrying.";
            }
            String result=note;
            h.ui.post(()->{
                if(h.isDestroyed())return;
                dialog.dismiss();
                if(pc==h.link){Toast.makeText(h,result,Toast.LENGTH_LONG).show();if(!h.busy)h.run("state");}
            });
        });
    }
}
