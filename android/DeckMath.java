package app.pulsedeck.control;

final class DeckMath {
    // Consume each Studio navigation once, leaving subsequent phone swipes alone.
    static final class StudioPage {
        String last="";
        int take(String id,int page,int count,boolean localOverride){
            if(id.isEmpty()||id.equals(last)||page<0||page>=count)return -1;
            last=id;
            return localOverride?-1:page;
        }
    }
    static int direction(float x,float y,float limit){
        if(Math.abs(x)>limit&&Math.abs(x)>2*Math.abs(y))return x<0?0:1;
        if(Math.abs(y)>limit&&Math.abs(y)>2*Math.abs(x))return y<0?2:3;
        return -1;
    }
    static String summary(int[] samples){
        int count=0,total=0,peak=0;
        for(int n:samples)if(n>=0&&n<=100){count++;peak=Math.max(peak,n);total+=n;}
        return count==0?"No readings available":"Average "+Math.round((float)total/count)+"%    Peak "+peak+"%    Samples "+count;
    }
    static int fader(float y,float top,float bottom){
        return Math.max(0,Math.min(100,Math.round(100*(bottom-y)/Math.max(1,bottom-top))));
    }
    static int dial(float dx,float dy,int previous){
        if(dx==0&&dy==0)return previous;
        double angle=(Math.toDegrees(Math.atan2(dy,dx))+225)%360;
        if(angle>270)return previous<50?0:100;
        return (int)Math.round(angle/2.7);
    }
    static boolean slow(boolean manual,boolean auto,int percent,boolean charging,boolean saver){
        return manual||(auto&&(saver||(!charging&&percent>=0&&percent<=20)));
    }
    static int delay(int failures){return Math.min(12000,600<<Math.min(5,Math.max(0,failures-1)));}
    static boolean probe(boolean safe,boolean hybrid,boolean wifi,boolean onCable,long now,long next){
        return safe&&hybrid&&wifi==onCable&&now>=next;
    }
    static boolean readOnly(String path,String body){
        return "state".equals(body)&&("/run".equals(path)||"/ping".equals(path)||"/assets".equals(path));
    }
}
