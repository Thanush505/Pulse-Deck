package app.pulsedeck.control;
import android.widget.*;
import android.view.*;
import java.util.*;
import android.content.*;

final class Clips {
    final Main h;
    final EditText field,filter;
    final LinearLayout shelf;
    final ArrayList<String> saved=new ArrayList<>();
    final Set<String> pins=new HashSet<>();
    Clips(Main host,LinearLayout box,EditText input,LinearLayout list){
        h=host;field=input;shelf=list;
        LinearLayout row=h.box(0);box.addView(row,-1,-2);
        h.add(row,h.button("Phone copy",()->{
            String s=field.getText().toString();
            if(!s.isEmpty()){h.getSystemService(ClipboardManager.class).setPrimaryClip(ClipData.newPlainText("Pulse",s));Share.note(h,"Copied to phone");}
        }),1,48);
        h.add(row,h.button("Clear clips",()->{saved.clear();pins.clear();draw();}),1,48);
        filter=new EditText(h);filter.setHint("Search kept clips");filter.setSaveEnabled(false);
        filter.setImportantForAutofill(View.IMPORTANT_FOR_AUTOFILL_NO);
        filter.addTextChangedListener(new android.text.TextWatcher(){
            public void beforeTextChanged(CharSequence s,int a,int b,int c){}
            public void onTextChanged(CharSequence s,int a,int b,int c){}
            public void afterTextChanged(android.text.Editable s){draw();}
        });
        box.addView(filter,-1,-2);box.addView(shelf,-1,-2);draw();
    }
    void keep(){
        String s=field.getText().toString();
        if(s.trim().isEmpty())return;
        saved.remove(s);
        if(saved.size()>=12){Share.note(h,"Remove a clip first. Maximum 12.");return;}
        saved.add(0,s);filter.setText("");draw();
    }
    void draw(){
        shelf.removeAllViews();filter.setVisibility(saved.isEmpty()?View.GONE:View.VISIBLE);
        String q=filter.getText().toString().toLowerCase(Locale.ROOT);
        for(boolean pinned:new boolean[]{true,false})for(String text:saved){
            if(pins.contains(text)!=pinned||!text.toLowerCase(Locale.ROOT).contains(q))continue;
            LinearLayout line=h.box(0);shelf.addView(line,-1,-2);
            Button pick=h.button(text,()->field.setText(text));pick.setMaxLines(1);pick.setSaveEnabled(false);
            h.add(line,h.button(pinned?"★":"☆",()->{if(pinned)pins.remove(text);else pins.add(text);draw();}),1,46);
            h.add(line,pick,4,46);
            h.add(line,h.button("×",()->{saved.remove(text);pins.remove(text);draw();}),1,46);
        }
    }
}
