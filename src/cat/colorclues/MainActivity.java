package cat.colorclues;

import android.Manifest;
import android.app.Activity;
import android.content.pm.ApplicationInfo;
import android.content.pm.PackageManager;
import android.os.Bundle;
import android.view.WindowManager;
import android.webkit.PermissionRequest;
import android.webkit.ValueCallback;
import android.webkit.WebChromeClient;
import android.webkit.WebResourceRequest;
import android.webkit.WebResourceResponse;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;

import java.io.ByteArrayInputStream;
import java.io.IOException;

/** Full-screen WebView over the files in assets/, served as https://localhost/ so the camera is allowed. */
public class MainActivity extends Activity {
    private static final String ORIGIN = "https://localhost/";
    private WebView web;
    private PermissionRequest waiting;

    @Override
    protected void onCreate(Bundle state) {
        super.onCreate(state);
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);

        // chrome://inspect only in debug builds (./build.sh install)
        boolean debug = (getApplicationInfo().flags & ApplicationInfo.FLAG_DEBUGGABLE) != 0;
        WebView.setWebContentsDebuggingEnabled(debug);
        web = new WebView(this);
        web.setBackgroundColor(0xff000000);
        WebSettings s = web.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);
        s.setMediaPlaybackRequiresUserGesture(false);
        s.setAllowFileAccess(false);
        web.setWebViewClient(new WebViewClient() {
            @Override
            public WebResourceResponse shouldInterceptRequest(WebView v, WebResourceRequest r) {
                return serve(r.getUrl().toString());
            }
        });
        web.setWebChromeClient(new WebChromeClient() {
            @Override
            public void onPermissionRequest(PermissionRequest r) {
                boolean camera = false;
                for (String res : r.getResources()) {
                    if (PermissionRequest.RESOURCE_VIDEO_CAPTURE.equals(res)) camera = true;
                }
                if (!camera || !r.getOrigin().toString().startsWith("https://localhost")) {
                    r.deny();
                } else if (checkSelfPermission(Manifest.permission.CAMERA) == PackageManager.PERMISSION_GRANTED) {
                    allow(r);
                } else {
                    waiting = r;
                    requestPermissions(new String[]{Manifest.permission.CAMERA}, 1);
                }
            }

            @Override
            public void onPermissionRequestCanceled(PermissionRequest r) {
                if (r == waiting) waiting = null;
            }
        });
        setContentView(web);
        web.loadUrl(ORIGIN + "index.html");
    }

    private static void allow(PermissionRequest r) {
        r.grant(new String[]{PermissionRequest.RESOURCE_VIDEO_CAPTURE});
    }

    private WebResourceResponse serve(String url) {
        if (url.startsWith(ORIGIN)) {
            String name = url.substring(ORIGIN.length()).split("[?#]")[0];
            String type = name.endsWith(".html") ? "text/html" : name.endsWith(".css") ? "text/css"
                    : name.endsWith(".js") ? "text/javascript" : name.endsWith(".png") ? "image/png"
                    : name.endsWith(".webmanifest") ? "application/manifest+json" : "application/octet-stream";
            try {
                return new WebResourceResponse(type, "UTF-8", getAssets().open(name));
            } catch (IOException e) {
                // falls through to an empty 404
            }
        }
        WebResourceResponse none = new WebResourceResponse("text/plain", "UTF-8", new ByteArrayInputStream(new byte[0]));
        none.setStatusCodeAndReasonPhrase(404, "Not Found");
        return none;
    }

    @Override
    public void onRequestPermissionsResult(int code, String[] perms, int[] results) {
        if (waiting == null) return;
        PermissionRequest r = waiting;
        waiting = null;
        if (results.length > 0 && results[0] == PackageManager.PERMISSION_GRANTED) allow(r);
        else r.deny();
    }

    @Override
    public void onBackPressed() {
        web.evaluateJavascript("window.appBack?appBack():false", new ValueCallback<String>() {
            @Override
            public void onReceiveValue(String used) {
                if (!"true".equals(used)) finish();
            }
        });
    }

    @Override
    protected void onPause() {
        super.onPause();
        // While the permission dialog is open the page is still waiting for the camera
        if (waiting == null) web.evaluateJavascript("window.camStop&&camStop()", null);
    }

    @Override
    protected void onResume() {
        super.onResume();
        web.evaluateJavascript("window.camStart&&camStart()", null);
    }

    @Override
    protected void onDestroy() {
        if (web != null) web.destroy();
        super.onDestroy();
    }
}
