package app.pulsedeck.control;
public class DeckMathTest {
    public static void main(String[] args){
        DeckMath.StudioPage sync=new DeckMath.StudioPage();
        assert sync.take("save",3,6,false)==3;
        assert sync.take("save",3,6,false)==-1;
        assert sync.take("tab",5,6,true)==-1;
        assert sync.take("tab",5,6,false)==-1;
        assert sync.take("bad",6,6,false)==-1;
        assert sync.take("next",0,6,false)==0;
        for(int n=0;n<=100;n++){
            assert DeckMath.fader(110-n,10,110)==n;
            double theta=Math.toRadians(135+n*2.7);
            assert DeckMath.dial((float)Math.cos(theta),(float)Math.sin(theta),n)==n;
        }
        assert DeckMath.fader(-50,10,100)==100;
        assert DeckMath.fader(150,10,100)==0;
        assert DeckMath.dial(0,1,5)==0;
        assert DeckMath.dial(0,1,95)==100;
        assert DeckMath.delay(1)==600&&DeckMath.delay(20)==12000;
        for(String path:new String[]{"/ping","/run","/assets"})assert DeckMath.readOnly(path,"state");
        assert !DeckMath.readOnly("/run","Copy");
        assert !DeckMath.readOnly("/run","volume=89");
        assert !DeckMath.readOnly("/slides","next");
        assert !DeckMath.readOnly("/mixer","state");
        assert DeckMath.slow(false,true,20,false,false);
        assert !DeckMath.slow(false,true,21,false,false);
        assert !DeckMath.slow(false,true,20,true,false);
        assert DeckMath.slow(false,true,70,true,true);
        assert !DeckMath.slow(false,false,10,false,true);
        assert DeckMath.slow(true,false,100,true,false);
        assert !DeckMath.slow(false,true,-1,false,false);
        assert DeckMath.probe(true,true,true,true,10,10);
        assert DeckMath.probe(true,true,false,false,11,10);
        assert !DeckMath.probe(false,true,true,true,11,10);
        assert !DeckMath.probe(true,true,true,false,10,10);
        assert !DeckMath.probe(true,true,true,true,9,10);
        assert !DeckMath.probe(true,false,true,true,11,10);
        assert DeckMath.direction(-65,12,55)==0;
        assert DeckMath.direction(65,12,55)==1;
        assert DeckMath.direction(1,-70,55)==2;
        assert DeckMath.direction(1,70,55)==3;
        assert DeckMath.direction(65,65,55)==-1;
        assert DeckMath.direction(0,54,55)==-1;
        assert DeckMath.summary(new int[]{-1,40,80}).equals("Average 60%    Peak 80%    Samples 2");
        assert DeckMath.summary(new int[]{-1}).equals("No readings available");
        System.out.println("Dial, fader, retry schedule and read-only retry policy passed");
    }
}
