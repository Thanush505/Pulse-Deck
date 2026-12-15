package app.pulsedeck.control;
import android.app.*;
import android.widget.*;
import android.view.*;
import android.content.*;
import android.text.*;
import java.util.*;
import org.json.*;

final class Shortcuts {
    static final String[] names={"Search","Keyboard","Pad","Screens","Mixer","PCs","Focus","Present","Apps","Timer","Stats","Spaces","Clips","Lock"};
    static void bar(Main h){
        h.quick.removeAllViews();
        String slots=Identity.prefs(h).getString("bar13","0,1,2,3");
        Runnable[] tasks={()->search(h),()->keyboard(h),()->Touchpad.open(h),()->Console.displays(h),h::mixer,()->Computers.show(h),()->h.run("Focus toggle"),()->new Presenter(h),()->Desk.apps(h),()->Desk.watch(h,true),()->Desk.watch(h,false),()->Smart.work(h,"","list"),()->Smart.clips(h),()->Smart.lock(h)};
        for(String slot:slots.split(",")){
            int i=Integer.parseInt(slot);
            Button b=h.button(names[i],tasks[i]);b.setTextSize(12);h.add(h.quick,b,i==1?4:3,44);
        }
    }
    static void configure(Main h){
        LinearLayout box=h.box(1);
        String[] saved=Identity.prefs(h).getString("bar13","0,1,2,3").split(",");
        Spinner[] list=new Spinner[4];
        for(int i=0;i<4;i++){
            list[i]=new Spinner(h);
            list[i].setAdapter(new ArrayAdapter<String>(h,android.R.layout.simple_spinner_dropdown_item,names));
            list[i].setSelection(Integer.parseInt(saved[i]));box.addView(list[i],-1,h.dp(52));
        }
        new AlertDialog.Builder(h).setTitle("Navigation shortcuts").setView(box).setNegativeButton("Cancel",null)
            .setPositiveButton("Save",(d,w)->{
                StringJoiner result=new StringJoiner(",");
                for(Spinner s:list)result.add(""+s.getSelectedItemPosition());
                Identity.prefs(h).edit().putString("bar13",result.toString()).apply();bar(h);
            }).show();
    }
    static void search(Main h){
        if(h.state==null)return;
        LinearLayout box=h.box(1),list=h.box(1);
        EditText query=new EditText(h);query.setSingleLine();query.setHint("Page, tile or action");
        box.addView(query,-1,h.dp(54));
        ScrollView scroll=new ScrollView(h);scroll.addView(list);box.addView(scroll);
        AlertDialog dialog=new AlertDialog.Builder(h).setTitle("Find a control").setView(box).setNegativeButton("Close",null).create();
        int revision=h.revision;
        Runnable render=()->{
            list.removeAllViews();
            if(h.state==null||h.revision!=revision){dialog.dismiss();return;}
            JSONObject design=h.state.optJSONObject("design");
            JSONArray pages=design.optJSONArray("pages");
            String term=query.getText().toString().trim().toLowerCase(Locale.ROOT);
            for(int p=0;p<pages.length();p++)for(int j=0;j<9;j++){
                final int page=p,index=j;
                JSONObject t=design.optJSONArray("tiles").optJSONArray(p).optJSONObject(j);
                String action=t.optString("kind");
                if(action.equals("Action"))action=h.state.optJSONArray("layouts").optJSONArray(p).optString(j);
                if(action.equals("Folder"))action="Folder → "+pages.optString(t.optInt("target"));
                String label=t.optString("label");
                String title=pages.optString(p)+"   /   "+(label.isEmpty()?action:label+" · "+action);
                if(!title.toLowerCase(Locale.ROOT).contains(term))continue;
                list.addView(h.button(title,()->{
                    dialog.dismiss();
                    if(h.state==null||h.revision!=revision)return;
                    h.choose(page);
                    View v=h.grid.getChildAt(index);
                    v.post(()->{v.requestRectangleOnScreen(new android.graphics.Rect(0,0,v.getWidth(),v.getHeight()));v.setAlpha(.4f);v.animate().alpha(1f).setDuration(600).start();});
                }),-1,h.dp(50));
            }
            if(list.getChildCount()==0)list.addView(h.text("No matches",15));
        };
        query.addTextChangedListener(new TextWatcher(){
            public void afterTextChanged(Editable e){render.run();}
            public void onTextChanged(CharSequence s,int a,int b,int c){}
            public void beforeTextChanged(CharSequence s,int a,int b,int c){}
        });
        dialog.show();render.run();
    }
    static void keyboard(Main h){InputDeck.open(h,0);}
    static void legacy(Main h){
        Link pc=h.link;
        if(pc==null||!pc.secure()||pc.device.isEmpty()){
            Toast.makeText(h,"Use trusted pairing over Wi-Fi or Auto USB",Toast.LENGTH_LONG).show();return;
        }
        LinearLayout box=h.box(1);ScrollView scroll=new ScrollView(h);scroll.addView(box);
        TextView note=h.text("Allow text in Studio → Devices. Focus the PC field first. Avoid private text.",14);
        box.addView(note);
        EditText field=new EditText(h);field.setHint("Type or paste here");field.setMinLines(2);field.setMaxLines(5);
        field.setFilters(new InputFilter[]{new InputFilter.LengthFilter(900)});
        field.setSaveEnabled(false);field.setImportantForAutofill(View.IMPORTANT_FOR_AUTOFILL_NO);
        field.setImeOptions(android.view.inputmethod.EditorInfo.IME_FLAG_NO_PERSONALIZED_LEARNING);
        box.addView(field,-1,-2);Desk.keypad(h,box,field);
        AlertDialog dialog=new AlertDialog.Builder(h).setTitle("Keyboard & clipboard").setView(scroll).setNegativeButton("Close",null).create();
        boolean[] pending={false};
        for(String op:new String[]{"type","copy","receive"}){
            String label=op.equals("type")?"Type in active PC window":op.equals("copy")?"Copy to PC clipboard":"Receive shared text from Studio";
            box.addView(h.button(label,()->{
                if(pending[0]||h.link!=pc)return;
                String text=field.getText().toString();
                boolean receive=op.equals("receive");
                if(!receive&&(text.isEmpty()||text.getBytes(java.nio.charset.StandardCharsets.UTF_8).length>1800||op.equals("type")&&(text.contains("\n")||text.contains("\t")))){
                    note.setText("Use up to 1800 UTF-8 bytes. Type accepts one line.");return;
                }
                pending[0]=true;note.setText("Sending…");
                h.worker.execute(()->{
                    try{
                        JSONObject data=new JSONObject().put("op",op);
                        if(!receive)data.put("text",text);
                        JSONObject reply=pc.send("/text",data.toString());
                        h.ui.post(()->{
                            pending[0]=false;if(!dialog.isShowing()||!h.visible||h.link!=pc)return;
                            if(receive){
                                String shared=reply.optString("text");
                                if(shared.isEmpty()){note.setText("Nothing waiting in Studio.");return;}
                                h.getSystemService(android.content.ClipboardManager.class).setPrimaryClip(ClipData.newPlainText("Pulse Deck",shared));
                                field.setText(shared);note.setText("Copied to Android clipboard");
                            }else note.setText("Sent to PC");
                        });
                    }catch(Exception error){
                        h.ui.post(()->{pending[0]=false;note.setText("Check Studio permission, connection and text length.");});
                    }
                });
            }),-1,h.dp(52));
        }
        dialog.show();
    }
}
