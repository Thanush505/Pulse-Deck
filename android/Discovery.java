package app.pulsedeck.control;

import android.app.AlertDialog;
import android.net.nsd.*;
import android.widget.*;
import android.view.View;
import java.net.Inet4Address;
import java.util.*;
import org.json.JSONArray;

/** DNS-SD supplies candidates only. Pairing requires a fingerprint check on the PC. */
final class Discovery implements NsdManager.DiscoveryListener {
    final Main host;
    final NsdManager manager;
    final LinearLayout list;
    final TextView hint;
    final ArrayDeque<NsdServiceInfo> queue=new ArrayDeque<>();
    final HashSet<String> known=new HashSet<>();
    boolean resolving,active;int generation;

    Discovery(Main activity){
        host=activity;
        manager=host.getSystemService(NsdManager.class);
        hint=host.text("Finding Pulse PCs on Wi-Fi…",14);
        list=host.box(1);
        host.root.addView(hint,-1,-2);
        host.root.addView(list,-1,-2);
    }
    void begin(){
        try{
            int run=++generation;active=true;
            manager.discoverServices("_pulsedeck._tcp.",NsdManager.PROTOCOL_DNS_SD,this);
            host.ui.postDelayed(()->{if(active&&generation==run){
                stop();
                hint.setText(known.isEmpty()?"No PC found. Use QR or retry.":"Verify the selected PC in Studio.");
                list.addView(host.button("Search again",()->host.home("Choose your PC or scan a QR code.")),-1,host.dp(48));
            }},12000);
        }catch(Exception e){active=false;hint.setText("Use QR pairing on this network.");}
    }
    void stop(){
        if(active){active=false;try{manager.stopServiceDiscovery(this);}catch(Exception ignored){}}
    }
    public void onDiscoveryStarted(String type){}
    public void onDiscoveryStopped(String type){}
    public void onServiceLost(NsdServiceInfo info){}
    public void onStartDiscoveryFailed(String type,int code){host.ui.post(()->{stop();hint.setText("Discovery unavailable. Scan the QR code.");});}
    public void onStopDiscoveryFailed(String type,int code){}
    public void onServiceFound(NsdServiceInfo info){
        host.ui.post(()->{if(active&&queue.size()<12){queue.add(info);next();}});
    }
    void next(){
        if(resolving||!active||queue.isEmpty())return;
        resolving=true;
        try{
            manager.resolveService(queue.remove(),new NsdManager.ResolveListener(){
                public void onResolveFailed(NsdServiceInfo info,int code){
                    host.ui.post(()->{resolving=false;next();});
                }
                public void onServiceResolved(NsdServiceInfo info){
                    host.ui.post(()->{resolving=false;if(active)add(info);next();});
                }
            });
        }catch(Exception e){resolving=false;}
    }
    void add(NsdServiceInfo info){
        byte[] value=info.getAttributes().get("sha256");
        if(!(info.getHost() instanceof Inet4Address)||info.getPort()!=8766||value==null)return;
        String ip=info.getHost().getHostAddress(),hash=new String(value);
        if(!hash.matches("[A-Fa-f0-9]{64}")||known.size()>=8||!known.add(ip))return;
        hint.setText("Nearby PCs · verify before pairing");
        for(String saved:Computers.saved(host)){
            if(!hash.equalsIgnoreCase(Computers.id(saved)))continue;
            try{
                String address="https://"+ip+":8766";
                JSONArray entry=new JSONArray(saved);
                if(!address.equals(entry.getString(0)))continue;
                list.addView(host.button("Reconnect · "+Computers.label(host,saved),()->host.connect(saved)),-1,host.dp(52));
                return;
            }catch(Exception ignored){}
        }
        list.addView(host.button("Pulse · "+ip,()->verify(ip,hash)),-1,host.dp(48));
    }
    void verify(String ip,String hash){
        EditText pin=new EditText(host);pin.setSingleLine();pin.setHint("8-character pairing code");
        new AlertDialog.Builder(host).setTitle("Verify "+ip)
            .setMessage("In Studio → Pair phone, confirm this discovery fingerprint matches exactly before entering the code.\n\n"+hash.substring(0,16))
            .setView(pin).setNegativeButton("Cancel",null)
            .setPositiveButton("Match & pair",(d,w)->host.connect(new JSONArray().put("https://"+ip+":8766").put(pin.getText().toString().trim().toLowerCase(Locale.ROOT)).put(hash).toString())).show();
    }
}
