package app.pulsedeck.control;
import java.nio.file.*;
public final class ReleaseCheckTest {
    public static void main(String[] args)throws Exception{
        assert ReleaseCheck.number("2.10")>ReleaseCheck.number("2.9.9");
        assert ReleaseCheck.number("2.4.0")==ReleaseCheck.number("2.4");
        assert ReleaseCheck.number("2.4.1")>ReleaseCheck.number("2.4");
        for(String invalid:new String[]{"2.4-beta","1","2.3.4.5","../4.2"}){
            try{ReleaseCheck.number(invalid);throw new AssertionError();}catch(IllegalArgumentException expected){}
        }
        if(args.length==4){
            assert ReleaseCheck.signed(args[0],args[1]);
            assert !ReleaseCheck.signed(args[0]+" ",args[1]);
            byte[] data=Files.readAllBytes(Paths.get(args[2]));
            assert ReleaseCheck.matches(data,args[3]);
            data[0]^=1;
            assert !ReleaseCheck.matches(data,args[3]);
        }
        System.out.println("Release checks passed");
    }
}
