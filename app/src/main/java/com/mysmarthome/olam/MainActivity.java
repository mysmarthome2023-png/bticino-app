package com.mysmarthome.olam;

import android.app.Activity;
import android.content.ActivityNotFoundException;
import android.content.Intent;
import android.content.pm.ActivityInfo;
import android.graphics.Color;
import android.net.Uri;
import android.os.Bundle;
import android.view.View;
import android.view.ViewGroup;
import android.view.Window;
import android.webkit.CookieManager;
import android.webkit.ValueCallback;
import android.webkit.WebChromeClient;
import android.webkit.WebResourceError;
import android.webkit.WebResourceRequest;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.FrameLayout;
import android.widget.Toast;
import android.widget.TextView;
import android.widget.PopupMenu;
import android.view.Gravity;
import android.view.Menu;
import android.graphics.drawable.GradientDrawable;
import android.provider.Settings;

public class MainActivity extends Activity {
    static final String HOME = "https://kids.hidabroot.org/";
    static final int FILE_REQ = 7;

    FrameLayout root;
    WebView web;
    View fullView;
    WebChromeClient.CustomViewCallback fullCb;
    ValueCallback<Uri[]> fileCb;
    TextView fab;

    int dp(int v) { return Math.round(v * getResources().getDisplayMetrics().density); }

    @Override
    protected void onCreate(Bundle saved) {
        super.onCreate(saved);
        Window w = getWindow();
        w.setStatusBarColor(Color.parseColor("#1F4FBF"));

        root = new FrameLayout(this);
        web = new WebView(this);
        root.addView(web, new FrameLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.MATCH_PARENT));
        setContentView(root);

        fab = new TextView(this);
        fab.setText("\u2630");
        fab.setTextSize(22);
        fab.setTextColor(Color.WHITE);
        fab.setGravity(Gravity.CENTER);
        fab.setContentDescription("תפריט");
        GradientDrawable bg = new GradientDrawable();
        bg.setShape(GradientDrawable.OVAL);
        bg.setColor(Color.parseColor("#D92B6CFF"));
        bg.setStroke(dp(2), Color.WHITE);
        fab.setBackground(bg);
        fab.setElevation(dp(6));
        FrameLayout.LayoutParams lp = new FrameLayout.LayoutParams(dp(52), dp(52), Gravity.BOTTOM | Gravity.START);
        lp.setMargins(dp(14), dp(14), dp(14), dp(90));
        root.addView(fab, lp);
        fab.setOnClickListener(v -> showMenu());

        WebSettings s = web.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);
        s.setDatabaseEnabled(true);
        s.setMediaPlaybackRequiresUserGesture(false);
        s.setLoadWithOverviewMode(true);
        s.setUseWideViewPort(true);
        s.setJavaScriptCanOpenWindowsAutomatically(true);
        s.setSupportMultipleWindows(false);
        s.setAllowFileAccess(false);

        CookieManager cm = CookieManager.getInstance();
        cm.setAcceptCookie(true);
        cm.setAcceptThirdPartyCookies(web, true);

        web.setWebViewClient(new WebViewClient() {
            @Override
            public boolean shouldOverrideUrlLoading(WebView v, WebResourceRequest r) {
                Uri u = r.getUrl();
                String scheme = u.getScheme() == null ? "" : u.getScheme();
                String host = u.getHost() == null ? "" : u.getHost();
                if (host.equals("accounts.google.com")) {
                    Toast.makeText(MainActivity.this, "התחברות עם גוגל לא עובדת בתוך אפליקציה. התחברו עם דוא״ל וסיסמה.", Toast.LENGTH_LONG).show();
                    return true;
                }
                if (scheme.equals("http") || scheme.equals("https")) return false;
                openOutside(u.toString(), scheme.equals("intent"));
                return true;
            }

            @Override
            public void onReceivedError(WebView v, WebResourceRequest r, WebResourceError e) {
                if (r.isForMainFrame()) showOffline();
            }

            @Override
            public void onPageFinished(WebView v, String url) {
                CookieManager.getInstance().flush();
            }
        });

        web.setWebChromeClient(new WebChromeClient() {
            @Override
            public void onShowCustomView(View view, CustomViewCallback cb) {
                if (fullView != null) { cb.onCustomViewHidden(); return; }
                fullView = view;
                fullCb = cb;
                root.addView(view, new FrameLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.MATCH_PARENT));
                web.setVisibility(View.GONE);
                fab.setVisibility(View.GONE);
                setRequestedOrientation(ActivityInfo.SCREEN_ORIENTATION_SENSOR_LANDSCAPE);
                immersive(true);
            }

            @Override
            public void onHideCustomView() { exitFull(); }

            @Override
            public boolean onShowFileChooser(WebView v, ValueCallback<Uri[]> cb, FileChooserParams p) {
                if (fileCb != null) fileCb.onReceiveValue(null);
                fileCb = cb;
                try {
                    startActivityForResult(p.createIntent(), FILE_REQ);
                } catch (ActivityNotFoundException e) {
                    fileCb = null;
                    return false;
                }
                return true;
            }
        });

        web.setDownloadListener((url, ua, cd, mime, len) -> openOutside(url, false));

        if (saved != null) {
            web.restoreState(saved);
        } else {
            Uri d = getIntent().getData();
            web.loadUrl(d != null ? d.toString() : HOME);
        }
    }

    void showMenu() {
        PopupMenu pm = new PopupMenu(this, fab);
        Menu m = pm.getMenu();
        m.add(0, 1, 0, "שידור המסך לטלוויזיה");
        m.add(0, 2, 1, "שיתוף הדף");
        m.add(0, 3, 2, "רענון");
        m.add(0, 4, 3, "דף הבית");
        pm.setOnMenuItemClickListener(it -> {
            switch (it.getItemId()) {
                case 1: cast(); break;
                case 2: share(); break;
                case 3: web.reload(); break;
                case 4: web.loadUrl(HOME); break;
            }
            return true;
        });
        pm.show();
    }

    void cast() {
        try {
            startActivity(new Intent("android.settings.CAST_SETTINGS"));
            return;
        } catch (Exception ignored) { }
        Intent sv = getPackageManager().getLaunchIntentForPackage("com.samsung.android.smartmirroring");
        if (sv != null) {
            try { startActivity(sv); return; } catch (Exception ignored) { }
        }
        Toast.makeText(this, "משכו את הסרגל העליון של המסך ובחרו ״Smart View״ או ״שידור מסך״ (Cast), ואז את הטלוויזיה.", Toast.LENGTH_LONG).show();
    }

    void share() {
        String url = web.getUrl();
        if (url == null || !url.startsWith("http")) url = HOME;
        Intent i = new Intent(Intent.ACTION_SEND);
        i.setType("text/plain");
        i.putExtra(Intent.EXTRA_TEXT, url);
        startActivity(Intent.createChooser(i, "שיתוף הדף"));
    }

    void openOutside(String url, boolean isIntent) {
        try {
            Intent i = isIntent ? Intent.parseUri(url, Intent.URI_INTENT_SCHEME) : new Intent(Intent.ACTION_VIEW, Uri.parse(url));
            startActivity(i);
        } catch (Exception ignored) { }
    }

    void immersive(boolean on) {
        View d = getWindow().getDecorView();
        d.setSystemUiVisibility(on
                ? View.SYSTEM_UI_FLAG_FULLSCREEN | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION | View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY
                : View.SYSTEM_UI_FLAG_VISIBLE);
    }

    void exitFull() {
        if (fullView == null) return;
        root.removeView(fullView);
        fullView = null;
        if (fullCb != null) fullCb.onCustomViewHidden();
        fullCb = null;
        web.setVisibility(View.VISIBLE);
        fab.setVisibility(View.VISIBLE);
        setRequestedOrientation(ActivityInfo.SCREEN_ORIENTATION_UNSPECIFIED);
        immersive(false);
    }

    void showOffline() {
        String html = "<!DOCTYPE html><html dir='rtl'><meta name='viewport' content='width=device-width,initial-scale=1'>"
                + "<body style='margin:0;height:100vh;display:grid;place-items:center;background:#2b6cff;color:#fff;font-family:sans-serif;text-align:center'>"
                + "<div><div style='font-size:72px'>&#9733;</div><h2>אין חיבור לאינטרנט</h2><p>בדקו את החיבור ונסו שוב</p>"
                + "<a href='" + HOME + "' style='display:inline-block;background:#ffd23f;color:#14183a;padding:14px 28px;border-radius:30px;font-weight:bold;text-decoration:none'>נסו שוב</a></div></body></html>";
        web.loadDataWithBaseURL(null, html, "text/html", "utf-8", null);
    }

    @Override
    protected void onActivityResult(int req, int res, Intent data) {
        if (req == FILE_REQ && fileCb != null) {
            fileCb.onReceiveValue(WebChromeClient.FileChooserParams.parseResult(res, data));
            fileCb = null;
            return;
        }
        super.onActivityResult(req, res, data);
    }

    @Override
    protected void onNewIntent(Intent intent) {
        super.onNewIntent(intent);
        Uri d = intent.getData();
        if (d != null) web.loadUrl(d.toString());
    }

    @Override
    @SuppressWarnings("deprecation")
    public void onBackPressed() {
        if (fullView != null) { exitFull(); return; }
        if (web.canGoBack()) { web.goBack(); return; }
        super.onBackPressed();
    }

    @Override
    protected void onSaveInstanceState(Bundle out) {
        super.onSaveInstanceState(out);
        web.saveState(out);
    }

    @Override
    protected void onPause() {
        super.onPause();
        CookieManager.getInstance().flush();
    }
}
