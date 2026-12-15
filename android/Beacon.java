package app.pulsedeck.control;
import android.bluetooth.*;
import android.bluetooth.le.*;
import android.os.ParcelUuid;
import android.widget.Toast;
import android.content.Context;

final class Beacon extends AdvertiseCallback {
    final Context ctx;
    BluetoothLeAdvertiser radio;
    Beacon(Context c){ctx=c;}
    void stop(){
        if(radio!=null)try{radio.stopAdvertising(this);}catch(Exception ignored){}
        radio=null;
    }
    void set(String id){
        stop();if(id.isEmpty())return;
        try{
            radio=ctx.getSystemService(BluetoothManager.class).getAdapter().getBluetoothLeAdvertiser();
            AdvertiseSettings s=new AdvertiseSettings.Builder().setAdvertiseMode(AdvertiseSettings.ADVERTISE_MODE_LOW_POWER)
                .setConnectable(false).setTxPowerLevel(AdvertiseSettings.ADVERTISE_TX_POWER_MEDIUM).build();
            radio.startAdvertising(s,new AdvertiseData.Builder().addServiceUuid(ParcelUuid.fromString(id)).build(),this);
        }catch(Exception e){onStartFailure(0);}
    }
    public void onStartSuccess(AdvertiseSettings s){Toast.makeText(ctx,"BLE beacon active",Toast.LENGTH_SHORT).show();}
    public void onStartFailure(int error){Toast.makeText(ctx,"BLE advertising unavailable. Check permissions and Bluetooth.",Toast.LENGTH_LONG).show();}
}
