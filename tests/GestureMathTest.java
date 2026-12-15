package app.pulsedeck.control;
public class GestureMathTest {
    public static void main(String[] args){
        assert GestureMath.scroll(-9)==-6 && GestureMath.scroll(7)==6;
        assert GestureMath.scroll(.9f)==0 && GestureMath.scroll(-1.2f)==-1;
        assert GestureMath.move(501)==500 && GestureMath.move(-582)==-500;
        assert GestureMath.scale(0,100,70)==1;
        assert GestureMath.scale(70,200,50)==4;
        assert GestureMath.tap(false,80) && !GestureMath.tap(true,86);
        assert !GestureMath.tap(false,350) && !GestureMath.tap(false,-1);
        System.out.println("Gesture tests passed");
    }
}
