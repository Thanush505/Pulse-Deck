package app.pulsedeck.control;
final class GestureMath {
    static int scroll(float value){return Math.max(-6,Math.min(6,(int)value));}
    static int move(float value){return Math.max(-500,Math.min(500,Math.round(value)));}
    static float scale(float distance,int speed,int accel){
        return speed/100f*(1+Math.min(distance/30,2)*accel/100);
    }
    static boolean tap(boolean moved,long ms){return !moved&&ms>=0&&ms<350;}
}
