package pl.streamdeck.deckqr;

import android.app.Activity;
import android.app.AlertDialog;
import android.content.DialogInterface;
import android.content.Intent;
import android.content.SharedPreferences;
import android.graphics.Color;
import android.net.Uri;
import android.os.Bundle;
import android.os.Handler;
import android.view.View;
import android.view.WindowManager;
import android.webkit.CookieManager;
import android.webkit.JsPromptResult;
import android.webkit.JsResult;
import android.webkit.WebChromeClient;
import android.widget.EditText;
import android.webkit.WebResourceError;
import android.webkit.WebResourceRequest;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;

/**
 * Deck QR: stream deck na telefonie przez Wi-Fi albo kabel.
 *
 * Laczenie: na komputerze strona z kodem QR (polacz.bat / polacz.command). Aparat telefonu otwiera adres
 * http://IP:port/polacz?k=KLUCZ, a strona ma przycisk "Otworz w aplikacji Deck QR" (deckqr://polacz?u=...&k=...).
 * Aplikacja zapamietuje adres i klucz. Kolejnosc prob: Wi-Fi (zapamietany komputer), potem kabel (localhost:8080).
 */
public class MainActivity extends Activity {
    private static final String KABEL = "http://localhost:8080/";
    private static final String PREFS = "deckqr";

    private WebView web;
    private final Handler handler = new Handler();
    private String[] adresy = new String[0];
    private int proba = 0;
    private final Runnable ponow = new Runnable() {
        @Override public void run() { polacz(); }
    };

    @Override
    protected void onCreate(Bundle state) {
        super.onCreate(state);
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);

        web = new WebView(this);
        web.setBackgroundColor(Color.parseColor("#0b0d12"));
        WebSettings s = web.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);
        s.setCacheMode(WebSettings.LOAD_NO_CACHE);
        CookieManager.getInstance().setAcceptCookie(true);

        web.setWebViewClient(new WebViewClient() {
            @Override
            public void onReceivedError(WebView view, WebResourceRequest req, WebResourceError err) {
                if (req.isForMainFrame()) nastepnyAdres();
            }

            @Override
            @SuppressWarnings("deprecation")
            public void onReceivedError(WebView view, int code, String desc, String url) {
                nastepnyAdres();
            }

            @Override
            public boolean shouldOverrideUrlLoading(WebView view, WebResourceRequest req) {
                return obsluzLink(req.getUrl());
            }

            @Override
            @SuppressWarnings("deprecation")
            public boolean shouldOverrideUrlLoading(WebView view, String url) {
                return obsluzLink(Uri.parse(url));
            }
        });

        // Okienka ze strony (confirm/alert/prompt), np. "Usunac przycisk?" w ustawieniach.
        // Bez tego WebView od razu odpowiada "nie" i przycisk Usun nic nie robi.
        web.setWebChromeClient(new WebChromeClient() {
            @Override
            public boolean onJsAlert(WebView view, String url, String message, final JsResult result) {
                new AlertDialog.Builder(MainActivity.this).setMessage(message)
                    .setPositiveButton("OK", new DialogInterface.OnClickListener() {
                        @Override public void onClick(DialogInterface d, int w) { result.confirm(); }
                    })
                    .setOnCancelListener(new DialogInterface.OnCancelListener() {
                        @Override public void onCancel(DialogInterface d) { result.confirm(); }
                    }).show();
                return true;
            }

            @Override
            public boolean onJsConfirm(WebView view, String url, String message, final JsResult result) {
                new AlertDialog.Builder(MainActivity.this).setMessage(message)
                    .setPositiveButton("Tak", new DialogInterface.OnClickListener() {
                        @Override public void onClick(DialogInterface d, int w) { result.confirm(); }
                    })
                    .setNegativeButton("Anuluj", new DialogInterface.OnClickListener() {
                        @Override public void onClick(DialogInterface d, int w) { result.cancel(); }
                    })
                    .setOnCancelListener(new DialogInterface.OnCancelListener() {
                        @Override public void onCancel(DialogInterface d) { result.cancel(); }
                    }).show();
                return true;
            }

            @Override
            public boolean onJsPrompt(WebView view, String url, String message, String def, final JsPromptResult result) {
                final EditText pole = new EditText(MainActivity.this);
                if (def != null) pole.setText(def);
                new AlertDialog.Builder(MainActivity.this).setMessage(message).setView(pole)
                    .setPositiveButton("OK", new DialogInterface.OnClickListener() {
                        @Override public void onClick(DialogInterface d, int w) { result.confirm(pole.getText().toString()); }
                    })
                    .setNegativeButton("Anuluj", new DialogInterface.OnClickListener() {
                        @Override public void onClick(DialogInterface d, int w) { result.cancel(); }
                    })
                    .setOnCancelListener(new DialogInterface.OnCancelListener() {
                        @Override public void onCancel(DialogInterface d) { result.cancel(); }
                    }).show();
                return true;
            }
        });

        setContentView(web);
        if (!zapiszZLinku(getIntent())) polacz();
    }

    @Override
    protected void onNewIntent(Intent intent) {
        super.onNewIntent(intent);
        setIntent(intent);
        zapiszZLinku(intent);
    }

    /** deckqr://polacz?u=http://IP:port&k=KLUCZ -> zapamietaj i polacz. True = byl link. */
    private boolean zapiszZLinku(Intent intent) {
        Uri d = intent == null ? null : intent.getData();
        if (d == null || !"deckqr".equals(d.getScheme()) || !"polacz".equals(d.getHost())) return false;
        String u = d.getQueryParameter("u"), k = d.getQueryParameter("k");
        if (u == null || k == null || k.isEmpty()) return false;
        Uri baza = Uri.parse(u);
        if (!"http".equals(baza.getScheme()) && !"https".equals(baza.getScheme())) return false;
        if (baza.getHost() == null || baza.getHost().isEmpty()) return false;
        String czysty = baza.getScheme() + "://" + baza.getHost() + (baza.getPort() > 0 ? ":" + baza.getPort() : "");
        getSharedPreferences(PREFS, MODE_PRIVATE).edit().putString("u", czysty).putString("k", k).apply();
        // Pierwsze wejscie z kluczem: serwer ustawia ciasteczko i przekierowuje na deck
        handler.removeCallbacks(ponow);
        adresy = new String[] { czysty + "/polacz?k=" + Uri.encode(k) + "&app=1", KABEL };
        proba = 0;
        web.loadUrl(adresy[0]);
        return true;
    }

    private boolean obsluzLink(Uri u) {
        if (u == null) return false;
        if ("deckqr".equals(u.getScheme())) {
            if ("zapomnij".equals(u.getHost())) {
                getSharedPreferences(PREFS, MODE_PRIVATE).edit().clear().apply();
                CookieManager.getInstance().removeAllCookies(null);
                polacz();
            } else if ("ponow".equals(u.getHost())) {
                polacz();
            } else {
                zapiszZLinku(new Intent(Intent.ACTION_VIEW, u));
            }
            return true;
        }
        return false;
    }

    /** Kolejnosc: zapamietany komputer przez Wi-Fi, potem kabel. */
    private void polacz() {
        handler.removeCallbacks(ponow);
        String u = getSharedPreferences(PREFS, MODE_PRIVATE).getString("u", null);
        adresy = u != null ? new String[] { u + "/", KABEL } : new String[] { KABEL };
        proba = 0;
        web.loadUrl(adresy[0]);
    }

    private void nastepnyAdres() {
        proba++;
        if (proba < adresy.length) {
            web.loadUrl(adresy[proba]);
            return;
        }
        String u = getSharedPreferences(PREFS, MODE_PRIVATE).getString("u", null);
        String gdzie = u == null
            ? "Zeskanuj kod QR z komputera aparatem telefonu<br><small>(na komputerze: polacz.bat albo polacz.command)</small><br>albo pod&#322;&#261;cz kabel."
            : "Nie ma po&#322;&#261;czenia z " + u.replace("<", "") + "<br><small>Sprawd&#378;, czy telefon i komputer s&#261; w tej samej sieci Wi-Fi "
              + "i czy deck dzia&#322;a.</small>";
        String html = "<html><head><meta name='viewport' content='width=device-width,initial-scale=1'></head>"
            + "<body style='margin:0;height:100vh;display:flex;align-items:center;justify-content:center;"
            + "background:#0b0d12;color:#e5e7eb;font:18px sans-serif;text-align:center;line-height:1.5'><div style='padding:24px'>"
            + "<div style='font-size:22px;font-weight:700;margin-bottom:8px'>Deck QR</div>" + gdzie
            + "<br><br><a href='deckqr://ponow' style='display:inline-block;padding:12px 22px;border-radius:999px;"
            + "background:#f5f5f7;color:#0b0d12;text-decoration:none;font-weight:700'>Spr&oacute;buj ponownie</a>"
            + (u == null ? "" : "<br><br><a href='deckqr://zapomnij' style='color:#9ca3af'>Zapomnij ten komputer</a>")
            + "<br><small style='opacity:.6'>Pr&oacute;buj&#281; sam co 5 s...</small></div></body></html>";
        web.loadDataWithBaseURL(null, html, "text/html", "utf-8", null);
        handler.removeCallbacks(ponow);
        handler.postDelayed(ponow, 5000);
    }

    @Override
    protected void onResume() {
        super.onResume();
        ukryjPaski();
    }

    @Override
    protected void onPause() {
        CookieManager.getInstance().flush();   // ciasteczko z kluczem zostaje po zamknieciu
        super.onPause();
    }

    @Override
    public void onWindowFocusChanged(boolean hasFocus) {
        super.onWindowFocusChanged(hasFocus);
        if (hasFocus) ukryjPaski();
    }

    @SuppressWarnings("deprecation")
    private void ukryjPaski() {
        getWindow().getDecorView().setSystemUiVisibility(
            View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY
            | View.SYSTEM_UI_FLAG_FULLSCREEN
            | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION
            | View.SYSTEM_UI_FLAG_LAYOUT_STABLE
            | View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION
            | View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN);
    }

    @Override
    public void onBackPressed() {
        // Wstecz nie zamyka decka przypadkiem; laczy od nowa.
        polacz();
    }

    @Override
    protected void onDestroy() {
        handler.removeCallbacks(ponow);
        web.destroy();
        super.onDestroy();
    }
}
