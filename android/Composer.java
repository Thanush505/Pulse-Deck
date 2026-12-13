package app.pulsedeck.control;
import android.app.AlertDialog;
import android.graphics.Color;
import android.text.InputFilter;
import android.view.*;
import android.widget.*;
import java.util.*;
import org.json.*;

final class Composer {
    static final String[] KINDS={"Action","Clock","Countdown","Pomodoro","Tasks","Calendar","Overdue","Radial","Master dial","Fader","Volume","Mic level","Now playing","Displays","CPU","RAM","GPU","Disk","Network","Battery","Alerts"};
    static final String[] COLORS={"#214e50","#304366","#493a68","#593c4b","#263346","#34624e","#303645","#633f31","#25445b"};
    final Main h;
    final Link link;
    final int revision,page;
    final boolean add;
    final JSONObject state;
    final JSONArray pages,tiles;
    final JSONArray[] changes=new JSONArray[9];
    final Board board;
    final EditText title;
    final AlertDialog dialog;
    final TextView info;
    final ArrayList<String> actions=new ArrayList<>();
    static void open(Main h,boolean add){
        if(h.state==null||h.link==null||!h.link.secure()||h.link.device.isEmpty()){
            Toast.makeText(h,"Approve trusted pairing in Studio first",Toast.LENGTH_LONG).show();return;
        }
        if(add&&h.state.optJSONObject("design").optJSONArray("pages").length()>=8){
            Toast.makeText(h,"Eight pages in use. Edit a page or remove one in Studio.",Toast.LENGTH_LONG).show();return;
        }
        new Composer(h,add);
    }
    Composer(Main host,boolean creating){
        h=host;link=h.link;add=creating;state=h.state;revision=h.revision;
        JSONObject design=state.optJSONObject("design");
        pages=design.optJSONArray("pages");page=add?pages.length():h.profile;
        tiles=add?null:design.optJSONArray("tiles").optJSONArray(page);
        JSONArray names=state.optJSONArray("actions");
        for(int i=0;i<names.length();i++)actions.add(names.optString(i));
        Collections.sort(actions,String.CASE_INSENSITIVE_ORDER);
        LinearLayout box=h.box(1);ScrollView scroll=new ScrollView(h);scroll.addView(box);
        title=new EditText(h);title.setSingleLine();title.setFilters(new InputFilter[]{new InputFilter.LengthFilter(20)});
        title.setText(add?"Page "+(page+1):pages.optString(page));title.setEnabled(add);box.addView(title,-1,-2);
        info=h.text("Tap any tile to customize. Changes stay here until saved.",14);box.addView(info);
        board=new Board(h);box.addView(board,-1,-2);
        if(add){
            String[] labels={"Copy","Paste","Undo","Save","Find","Screenshot","Task view","Mute","Play / pause"};
            String[] icons={"⧉","▤","↶","↓","⌕","⌗","▦","◖","▷"};
            for(int i=0;i<9;i++)changes[i]=new JSONArray().put(labels[i]).put("Action").put("").put(icons[i]).put(COLORS[i]).put(18).put("None");
        }
        dialog=new AlertDialog.Builder(h).setTitle(add?"Create page":"Customize page").setView(scroll)
            .setNegativeButton("Cancel",null).setPositiveButton("Save to PC",null).show();
        dialog.getButton(-1).setOnClickListener(v->save());
        draw();
    }
    JSONArray read(int i){
        if(changes[i]!=null)return changes[i];
        JSONObject t=tiles.optJSONObject(i);
        return new JSONArray().put(state.optJSONArray("layouts").optJSONArray(page).optString(i)).put(t.optString("kind"))
            .put(t.optString("label")).put(t.optString("icon")).put(t.optString("color")).put(t.optInt("radius")).put(t.optString("animation"));
    }
    void draw(){
        board.removeAllViews();
        for(int i=0;i<9;i++){
            int n=i;JSONArray a=read(i);
            String label=a.optString(2);
            if(label.isEmpty())label=a.optString(1).equals("Action")?a.optString(0):a.optString(1);
            Button b=h.button((a.optString(1).equals("Action")?a.optString(3):"◇")+"\n"+label,()->edit(n));
            h.paint(b,Color.parseColor(a.optString(4)));b.setTextSize(13);
            ((android.graphics.drawable.GradientDrawable)b.getBackground()).setCornerRadius(h.dp(a.optInt(5)));
            b.setTag(add?new JSONArray().put(i%3*4).put(i/3*4).put(4).put(4):tiles.optJSONObject(i).optJSONArray("rect"));board.addView(b);
        }
    }
    Spinner spinner(LinearLayout box,String label,List<String> list,String current){
        box.addView(h.text(label,13));Spinner s=new Spinner(h);
        s.setAdapter(new ArrayAdapter<String>(h,android.R.layout.simple_spinner_dropdown_item,list));
        s.setSelection(Math.max(0,list.indexOf(current)));box.addView(s,-1,h.dp(48));return s;
    }
    EditText field(LinearLayout box,String label,String value,int max){
        EditText f=new EditText(h);f.setSingleLine();f.setHint(label);f.setFilters(new InputFilter[]{new InputFilter.LengthFilter(max)});
        f.setText(value);box.addView(f,-1,-2);return f;
    }
    void edit(int i){
        JSONArray a=read(i);
        LinearLayout box=h.box(1);ScrollView scroll=new ScrollView(h);scroll.addView(box);
        Spinner kind=spinner(box,"Widget",Arrays.asList(KINDS),a.optString(1));
        Spinner action=spinner(box,"Shortcut for Action tiles",actions,a.optString(0));
        EditText label=field(box,"Optional label",a.optString(2),24),icon=field(box,"Action icon",a.optString(3),6);
        String[] color={a.optString(4)};
        LinearLayout swatches=h.box(0);HorizontalScrollView strip=new HorizontalScrollView(h);
        strip.addView(swatches);box.addView(strip,-1,h.dp(56));
        for(String c:COLORS){
            Button b=h.button(c.equalsIgnoreCase(color[0])?"✓":"",()->{
                color[0]=c;
                for(int j=0;j<swatches.getChildCount();j++)((Button)swatches.getChildAt(j)).setText(c.equals(COLORS[j])?"✓":"");
            });
            h.paint(b,Color.parseColor(c));swatches.addView(b,h.dp(48),h.dp(46));
        }
        box.addView(h.text("Corner radius",13));SeekBar radius=new SeekBar(h);radius.setMax(60);radius.setProgress(a.optInt(5));box.addView(radius,-1,h.dp(45));
        Spinner motion=spinner(box,"Motion",Arrays.asList("None","Glow","Float"),a.optString(6));
        if(!add)box.addView(h.text("Replacing this tile removes its image, folder link, app channel and tap gestures. Use Studio to edit those fields.",13));
        new AlertDialog.Builder(h).setTitle("Tile "+(i+1)).setView(scroll).setNegativeButton("Cancel",null)
            .setPositiveButton("Apply",(d,w)->{
                changes[i]=new JSONArray().put(action.getSelectedItem()).put(kind.getSelectedItem()).put(label.getText().toString().trim())
                    .put(icon.getText().toString()).put(color[0]).put(radius.getProgress()).put(motion.getSelectedItem());
                draw();
            }).show();
    }
    void save(){
        if(link!=h.link)return;
        String name=title.getText().toString().trim();
        if(name.isEmpty()){title.setError("Choose a name");return;}
        if(add)for(int n=0;n<pages.length();n++)if(name.equals(pages.optString(n))){title.setError("Name already used");return;}
        JSONArray entries=new JSONArray();
        for(JSONArray item:changes)entries.put(item==null?JSONObject.NULL:item);
        dialog.getButton(-1).setEnabled(false);dialog.getButton(-2).setEnabled(false);
        dialog.setCancelable(false);board.setVisibility(View.GONE);title.setEnabled(false);info.setText("Saving…");
        h.worker.execute(()->{
            String error="";
            try{
                JSONObject request=new JSONObject().put("revision",revision).put("page",page).put("name",name).put("tiles",entries);
                link.send("/compose",request.toString());
            }catch(Exception e){error="PC response 409".equals(e.getMessage())?"Page changed. Reopen the editor.":"Save unconfirmed. Check the PC before retrying.";}
            final String note=error;
            h.ui.post(()->{
                if(h.isDestroyed())return;
                dialog.dismiss();if(h.link!=link)return;
                if(note.isEmpty()){h.afterEdit=page;h.automatic=false;}
                Toast.makeText(h,note.isEmpty()?"Saved to PC":note,Toast.LENGTH_LONG).show();
                if(!h.busy)h.run("state");
            });
        });
    }
}
