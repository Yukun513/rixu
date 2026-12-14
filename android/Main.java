package cn.rixu.journal;

import android.app.*;
import android.app.usage.*;
import android.content.*;
import android.os.Bundle;
import android.provider.Settings;
import android.webkit.*;
import android.widget.FrameLayout;

public class Main extends Activity {
    private WebView view;
    private SharedPreferences prefs;
    @Override public void onCreate(Bundle saved) {
        super.onCreate(saved);
        prefs = getSharedPreferences("journal", MODE_PRIVATE);
        view = new WebView(this);
        FrameLayout frame = new FrameLayout(this);
        frame.setFitsSystemWindows(true);
        frame.addView(view);
        setContentView(frame);
        view.getSettings().setJavaScriptEnabled(true);
        view.getSettings().setAllowFileAccess(false);
        view.getSettings().setAllowContentAccess(false);
        view.getSettings().setBlockNetworkLoads(true);
        view.setWebChromeClient(new WebChromeClient());
        view.setWebViewClient(new WebViewClient(){
            @Override public boolean shouldOverrideUrlLoading(WebView v, WebResourceRequest r) { return true; }
        });
        view.addJavascriptInterface(new Bridge(),"Rixu");
        view.loadUrl("file:///android_asset/index.html");
    }
    @Override protected void onResume() {
        super.onResume();
        view.onResume();
        view.evaluateJavascript("window.refreshDiary && window.refreshDiary()",null);
    }
    @Override protected void onPause() {
        view.onPause();
        super.onPause();
    }
    @Override public void onDestroy() {view.destroy();super.onDestroy();}
    public final class Bridge {
        @JavascriptInterface public String read() {return prefs.getString("entries","{}");}
        @JavascriptInterface public boolean save(String s) {return prefs.edit().putString("entries",s).commit();}
        @JavascriptInterface public long now() {return System.currentTimeMillis();}
        @JavascriptInterface public boolean access() {
            AppOpsManager ops=getSystemService(AppOpsManager.class);
            return ops.checkOpNoThrow(AppOpsManager.OPSTR_GET_USAGE_STATS,android.os.Process.myUid(),getPackageName())==AppOpsManager.MODE_ALLOWED;
        }
        @JavascriptInterface public void permission() {
            runOnUiThread(()->{
                try {startActivity(new Intent(Settings.ACTION_USAGE_ACCESS_SETTINGS));}
                catch(ActivityNotFoundException e) {android.widget.Toast.makeText(Main.this,"请在设置中搜索使用情况访问权限",1).show();}
            });
        }
        @JavascriptInterface public String review(long start) {
            long time=now(),end=Math.min(time,start+Review.WINDOW);
            if (!access() || time<start || time-start>48*3600000L) return "unknown";
            try {
                UsageEvents events=getSystemService(UsageStatsManager.class).queryEvents(start,end+1);
                if (events==null) return "unknown";
                Review r=new Review(start);
                UsageEvents.Event evt=new UsageEvents.Event();
                while(events.hasNextEvent()){
                    events.getNextEvent(evt);
                    int type=evt.getEventType();
                    if(type==UsageEvents.Event.DEVICE_SHUTDOWN || type==UsageEvents.Event.DEVICE_STARTUP) return "unknown";
                    if(type==UsageEvents.Event.SCREEN_NON_INTERACTIVE || type==UsageEvents.Event.SCREEN_INTERACTIVE)
                        r.change(evt.getTimeStamp(),type==UsageEvents.Event.SCREEN_INTERACTIVE);
                }
                return r.finish(end,time-start>=Review.WINDOW);
            } catch(RuntimeException ex){return "unknown";}
        }
    }
}
