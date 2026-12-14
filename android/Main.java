package cn.rixu.journal;

import android.app.*;
import java.io.*;
import android.util.Base64;
import android.net.Uri;
import android.app.usage.*;
import android.content.*;
import android.os.Bundle;
import android.provider.Settings;
import android.webkit.*;
import android.widget.FrameLayout;
import java.net.*;
import java.nio.charset.StandardCharsets;
import org.json.*;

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
        view.getSettings().setDomStorageEnabled(true); // 存智谱 Key/蛋白质目标，否则 localStorage 静默失效
        view.getSettings().setAllowFileAccess(false);
        view.getSettings().setAllowContentAccess(false);
        view.getSettings().setBlockNetworkLoads(false) // 饮食拍照 AI 识别需联网调国内模型 API;
        view.setWebChromeClient(new WebChromeClient(){
            @Override public boolean onShowFileChooser(WebView w, ValueCallback<Uri[]> cb, FileChooserParams args){
                if(picker!=null) picker.onReceiveValue(null);
                picker=cb;
                Intent i=new Intent(Intent.ACTION_OPEN_DOCUMENT).addCategory(Intent.CATEGORY_OPENABLE).setType("image/*");
                try {startActivityForResult(i,31);}
                catch(ActivityNotFoundException ex){picker=null;cb.onReceiveValue(null);}
                return true;
            }
        });
        view.setWebViewClient(new WebViewClient(){
            @Override public boolean shouldOverrideUrlLoading(WebView v, WebResourceRequest r) { return true; }
        });
        view.addJavascriptInterface(new Bridge(),"Rixu");
        view.loadUrl("file:///android_asset/index.html");
    }
    private ValueCallback<Uri[]> picker;
    @Override protected void onActivityResult(int code,int result,Intent data){
        super.onActivityResult(code,result,data);
        if(code==31 && picker!=null){
            Uri uri=result==RESULT_OK && data!=null ? data.getData():null;
            picker.onReceiveValue(uri!=null && "content".equals(uri.getScheme()) ? new Uri[]{uri}:null);
            picker=null;
        }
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
        private File file(String id) throws IOException {
            if(id==null || !id.matches("[a-f0-9]{32}"))throw new IOException();
            return new File(getFilesDir(),id+".jpg");
        }
        @JavascriptInterface public String storePhoto(String s){
            String id=java.util.UUID.randomUUID().toString().replace("-","");
            try(FileOutputStream f=new FileOutputStream(file(id))){
                byte[] b=Base64.decode(s,Base64.NO_WRAP);
                if(b.length>1800000)throw new IOException();
                f.write(b);return id;
            } catch(Exception e){removePhoto(id);return "";}
        }
        @JavascriptInterface public String photo(String id){
            try(FileInputStream f=new FileInputStream(file(id))){
                byte[] b=new byte[(int)file(id).length()];
                new DataInputStream(f).readFully(b);
                return Base64.encodeToString(b,Base64.NO_WRAP);
            } catch(Exception e){return "";}
        }
        @JavascriptInterface public void removePhoto(String id){
            try{file(id).delete();}catch(Exception ignored){}
        }

        @JavascriptInterface public void recognize(String key, String image, String cbId){
            // 饮食拍照识别：WebView 直连智谱会被 CORS 拦，改原生 HTTPS 转发，结果经回调回页面
            new Thread(() -> {
                String out = "{}";
                try {
                    JSONObject msg = new JSONObject().put("role", "user").put("content", new JSONArray()
                        .put(new JSONObject().put("type", "image_url")
                            .put("image_url", new JSONObject().put("url", image)))
                        .put(new JSONObject().put("type", "text")
                            .put("text", "识别图中食物，估算总热量(kcal)和蛋白质(g)。只回复JSON：{\"name\":\"食物名\",\"kcal\":数字,\"protein\":数字}")));
                    byte[] body = new JSONObject().put("model", "glm-4.6v-flash")
                        .put("messages", new JSONArray().put(msg)).toString()
                        .getBytes(StandardCharsets.UTF_8);
                    HttpURLConnection c = (HttpURLConnection) new URL(
                        "https://open.bigmodel.cn/api/paas/v4/chat/completions").openConnection();
                    c.setRequestMethod("POST");
                    c.setConnectTimeout(15000); c.setReadTimeout(60000);
                    c.setRequestProperty("Content-Type", "application/json");
                    c.setRequestProperty("Authorization", "Bearer " + key);
                    c.setDoOutput(true);
                    try (OutputStream os = c.getOutputStream()) { os.write(body); }
                    InputStream in = c.getResponseCode() < 400 ? c.getInputStream() : c.getErrorStream();
                    if (in != null) try (ByteArrayOutputStream b = new ByteArrayOutputStream()) {
                        byte[] buf = new byte[8192]; int n;
                        while ((n = in.read(buf)) > 0 && b.size() < 1000000) b.write(buf, 0, n);
                        out = b.toString("UTF-8");
                    }
                } catch (Exception ignored) {}
                String js = "window.__rixuCb&&window.__rixuCb[" + JSONObject.quote(cbId) + "]("
                    + JSONObject.quote(out) + ")";
                runOnUiThread(() -> view.evaluateJavascript(js, null));
            }).start();
        }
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
