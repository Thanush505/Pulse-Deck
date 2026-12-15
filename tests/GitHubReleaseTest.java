package app.pulsedeck.control;

import java.nio.file.*;
import org.json.*;

/** Run with -ea and org.json. Pass the artifact directory to test both sources offline. */
public class GitHubReleaseTest {
    public static void main(String[] args)throws Exception{
        String v=ReleaseCheck.VERSION,base="PulseDeck-"+v;
        if(args.length==0){
            GitHubRelease.Result r=GitHubRelease.latest("2.6",GitHubRelease::get);
            System.out.println("GitHub returned "+r.version);
            assert !r.url.isEmpty();
            assert ReleaseCheck.matches(GitHubRelease.get(r.url,32000000),r.hash);
            return;
        }
        Path dir=Paths.get(args[0]);
        for(boolean attached:new boolean[]{true,false}){
            JSONObject info=new JSONObject().put("draft",false).put("prerelease",false)
                .put("body","Notes").put("tag_name","v"+v);
            JSONArray assets=new JSONArray();
            if(attached)for(String suffix:new String[]{"-Setup.exe",".apk","-release.json"})
                assets.put(new JSONObject().put("name",base+suffix).put("state","uploaded"));
            info.put("assets",assets);
            String prefix=attached?"https://github.com/Thanush505/Pulse-Deck/releases/download/v"+v+"/":
                "https://raw.githubusercontent.com/Thanush505/Pulse-Deck/refs/heads/downloads/v"+v+"/";
            GitHubRelease.Read read=(url,max)->{
                if(url.equals(GitHubRelease.API))return info.toString().getBytes("UTF-8");
                assert url.equals(prefix+base+"-release.json");
                return Files.readAllBytes(dir.resolve(base+"-release.json"));
            };
            for(String old:new String[]{"2.5","2.5.1","2.5.2","2.6"}){
                GitHubRelease.Result r=GitHubRelease.latest(old,read);
                assert r.url.equals(prefix+base+".apk")&&r.notes.equals("Notes");
                byte[] apk=Files.readAllBytes(dir.resolve(base+".apk"));
                assert ReleaseCheck.matches(apk,r.hash);
                apk[0]^=1;
                assert !ReleaseCheck.matches(apk,r.hash);
            }
            assert GitHubRelease.latest(v,read).url.isEmpty();
        }
        System.out.println("Both Android update paths passed");
    }
}
