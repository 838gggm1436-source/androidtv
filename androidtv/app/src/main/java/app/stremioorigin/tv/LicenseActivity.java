package app.stremioorigin.tv;

import android.app.Activity;
import android.content.Intent;
import android.graphics.drawable.GradientDrawable;
import android.graphics.drawable.StateListDrawable;
import android.os.Bundle;
import android.text.InputType;
import android.view.Gravity;
import android.view.View;
import android.view.Window;
import android.view.inputmethod.EditorInfo;
import android.widget.Button;
import android.widget.EditText;
import android.widget.FrameLayout;
import android.widget.ImageView;
import android.widget.LinearLayout;
import android.widget.TextView;
import android.graphics.Bitmap;
import java.io.BufferedReader;
import java.io.InputStreamReader;
import java.io.OutputStream;
import java.net.ServerSocket;
import java.net.Socket;
import java.net.URLDecoder;
import com.google.zxing.BarcodeFormat;
import com.google.zxing.common.BitMatrix;
import com.google.zxing.qrcode.QRCodeWriter;

public class LicenseActivity extends Activity {
    static final int ACC = 0xFF8E73F2, ACC2 = 0xFFB39DFF, WHITE = 0xFFFFFFFF,
            DIM = 0xB3FFFFFF, ERR = 0xFFFF7B7B;
    EditText box;
    Button btn;
    TextView msg;

    int dp(int v) {
        return (int) (v * getResources().getDisplayMetrics().density + 0.5f);
    }

    GradientDrawable shape(int fill, int radius, int stroke, int strokeColor) {
        GradientDrawable g = new GradientDrawable();
        g.setColor(fill);
        g.setCornerRadius(dp(radius));
        if (stroke > 0) g.setStroke(dp(stroke), strokeColor);
        return g;
    }

    TextView label(String s, int sp, int color, boolean bold) {
        TextView t = new TextView(this);
        t.setText(s);
        t.setTextSize(sp);
        t.setTextColor(color);
        t.setGravity(Gravity.CENTER);
        if (bold) t.setTypeface(android.graphics.Typeface.DEFAULT_BOLD);
        return t;
    }

    @Override
    protected void onCreate(Bundle b) {
        try { requestWindowFeature(Window.FEATURE_NO_TITLE); } catch (Exception e) { }
        super.onCreate(b);

        FrameLayout root = new FrameLayout(this);
        root.setBackground(new GradientDrawable(GradientDrawable.Orientation.TL_BR,
                new int[]{0xFF0C0B1F, 0xFF191040, 0xFF2E1A7A}));

        LinearLayout card = new LinearLayout(this);
        card.setOrientation(LinearLayout.VERTICAL);
        card.setGravity(Gravity.CENTER_HORIZONTAL);
        card.setPadding(dp(44), dp(36), dp(44), dp(36));
        card.setBackground(shape(0x1AFFFFFF, 28, 1, 0x33FFFFFF));
        root.addView(card, new FrameLayout.LayoutParams(dp(560),
                FrameLayout.LayoutParams.WRAP_CONTENT, Gravity.CENTER));

        ImageView iv = new ImageView(this);
        try {
            iv.setImageDrawable(getPackageManager().getApplicationIcon(getApplicationInfo()));
        } catch (Exception e) { }
        card.addView(iv, new LinearLayout.LayoutParams(dp(84), dp(84)));

        TextView title = label("F1", 34, WHITE, true);
        card.addView(title);
        TextView sub = label("تفعيل الاشتراك", 20, DIM, false);
        LinearLayout.LayoutParams sp = new LinearLayout.LayoutParams(
                LinearLayout.LayoutParams.WRAP_CONTENT, LinearLayout.LayoutParams.WRAP_CONTENT);
        sp.bottomMargin = dp(26);
        card.addView(sub, sp);

        box = new EditText(this);
        box.setHint("XXXX-XXXX-XXXX");
        box.setHintTextColor(0x66FFFFFF);
        box.setTextColor(WHITE);
        box.setTextSize(24);
        box.setGravity(Gravity.CENTER);
        box.setSingleLine(true);
        box.setLetterSpacing(0.1f);
        box.setInputType(InputType.TYPE_CLASS_TEXT | InputType.TYPE_TEXT_FLAG_CAP_CHARACTERS);
        box.setImeOptions(EditorInfo.IME_FLAG_NO_EXTRACT_UI | EditorInfo.IME_ACTION_DONE);
        StateListDrawable bs = new StateListDrawable();
        bs.addState(new int[]{android.R.attr.state_focused}, shape(0x26FFFFFF, 16, 3, ACC2));
        bs.addState(new int[]{}, shape(0x14FFFFFF, 16, 1, 0x33FFFFFF));
        box.setBackground(bs);
        LinearLayout.LayoutParams bp = new LinearLayout.LayoutParams(
                LinearLayout.LayoutParams.MATCH_PARENT, dp(64));
        bp.bottomMargin = dp(18);
        card.addView(box, bp);
        box.setOnEditorActionListener(new TextView.OnEditorActionListener() {
            public boolean onEditorAction(TextView v, int id, android.view.KeyEvent e) {
                go(box.getText().toString().trim().toUpperCase());
                return true;
            }
        });

        btn = new Button(this);
        btn.setAllCaps(false);
        btn.setText("تفعيل");
        btn.setTextSize(22);
        btn.setTextColor(WHITE);
        btn.setTypeface(android.graphics.Typeface.DEFAULT_BOLD);
        btn.setStateListAnimator(null);
        StateListDrawable ps = new StateListDrawable();
        ps.addState(new int[]{-android.R.attr.state_enabled}, shape(0x558E73F2, 32, 0, 0));
        ps.addState(new int[]{android.R.attr.state_focused}, shape(ACC2, 32, 3, WHITE));
        ps.addState(new int[]{android.R.attr.state_pressed}, shape(ACC2, 32, 0, 0));
        ps.addState(new int[]{}, shape(ACC, 32, 0, 0));
        btn.setBackground(ps);
        card.addView(btn, new LinearLayout.LayoutParams(
                LinearLayout.LayoutParams.MATCH_PARENT, dp(60)));
        btn.setOnClickListener(new View.OnClickListener() {
            public void onClick(View v) {
                go(box.getText().toString().trim().toUpperCase());
            }
        });

        msg = label("", 18, DIM, false);
        msg.setMinHeight(dp(28));
        LinearLayout.LayoutParams mp = new LinearLayout.LayoutParams(
                LinearLayout.LayoutParams.MATCH_PARENT, LinearLayout.LayoutParams.WRAP_CONTENT);
        mp.topMargin = dp(20);
        card.addView(msg, mp);

        qrHint = label("امسح الباركود واكتب الكود من هاتفك", 16, DIM, false);
        FrameLayout.LayoutParams fh = new FrameLayout.LayoutParams(
                dp(190), FrameLayout.LayoutParams.WRAP_CONTENT, Gravity.TOP | Gravity.LEFT);
        fh.leftMargin = dp(28);
        fh.topMargin = dp(28) + dp(170);
        root.addView(qrHint, fh);
        qrView = new ImageView(this);
        FrameLayout.LayoutParams qp;
        qp = new FrameLayout.LayoutParams(dp(170), dp(170), Gravity.TOP | Gravity.LEFT);
        qp.leftMargin = dp(28);
        qp.topMargin = dp(28);
        root.addView(qrView, qp);
        qrHint.setVisibility(View.GONE);
        qrView.setVisibility(View.GONE);
        startPhone();

        setContentView(root);

        String s = LicenseManager.saved(this);
        if (s != null) {
            box.setVisibility(View.GONE);
            btn.setVisibility(View.GONE);
            box.setText(s);
            go(s);
        } else {
            box.requestFocus();
        }
    }

    ImageView qrView;
    TextView qrHint;
    ServerSocket srv;
    String tok;

    static final String PAGE = "<!doctype html><html dir='rtl'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'>"
        + "<style>body{margin:0;padding:52px 20px;background:#0c0b11;color:#fff;font:18px sans-serif;text-align:center}"
        + "input{width:100%;max-width:420px;box-sizing:border-box;font-size:22px;padding:16px;border-radius:14px;border:2px solid #8e73f2;background:#16131f;color:#fff;text-align:center;letter-spacing:2px}"
        + "button{margin-top:16px;font-size:20px;font-weight:700;padding:14px 40px;border:0;border-radius:14px;background:#8e73f2;color:#fff}</style></head><body>"
        + "<h2>تفعيل الاشتراك</h2><input id='c' dir='ltr' autocomplete='off' autocapitalize='characters' placeholder='XXXX-XXXX-XXXX'><br>"
        + "<button onclick='go()'>تفعيل</button><p id='m'></p><script>var m=document.getElementById('m');"
        + "function go(){var x=new XMLHttpRequest();x.open('GET',location.pathname+'/set?code='+encodeURIComponent(document.getElementById('c').value.trim()));"
        + "x.onload=function(){m.textContent=x.status==204?'تم الإرسال إلى التلفاز':'الكود غير مكتمل'};"
        + "x.onerror=function(){m.textContent='تعذّر الاتصال بالتلفاز'};x.send()}</script></body></html>";

    String lanIp() {
        try {
            for (java.util.Enumeration<java.net.NetworkInterface> en = java.net.NetworkInterface.getNetworkInterfaces(); en.hasMoreElements();) {
                java.net.NetworkInterface ni = en.nextElement();
                if (!ni.isUp() || ni.isLoopback()) continue;
                for (java.util.Enumeration<java.net.InetAddress> ad = ni.getInetAddresses(); ad.hasMoreElements();) {
                    java.net.InetAddress ia = ad.nextElement();
                    if (!(ia instanceof java.net.Inet4Address) || ia.isLoopbackAddress()) continue;
                    String h = ia.getHostAddress();
                    if (h.startsWith("169.254.") || h.startsWith("192.168.49.")) continue;
                    return h;
                }
            }
        } catch (Exception e) { }
        return null;
    }

    void startPhone() {
        final String ip = lanIp();
        if (ip == null) return;
        tok = Long.toHexString(new java.security.SecureRandom().nextLong() & Long.MAX_VALUE);
        new Thread(new Runnable() {
            public void run() {
                try {
                    srv = new ServerSocket(0);
                    String url = "http://" + ip + ":" + srv.getLocalPort() + "/t/" + tok;
                    BitMatrix m = new QRCodeWriter().encode(url, BarcodeFormat.QR_CODE, 300, 300);
                    final Bitmap bm = Bitmap.createBitmap(300, 300, Bitmap.Config.ARGB_8888);
                    for (int x = 0; x < 300; x++) for (int y = 0; y < 300; y++) bm.setPixel(x, y, m.get(x, y) ? 0xFF000000 : 0xFFFFFFFF);
                    runOnUiThread(new Runnable() {
                        public void run() {
                            qrView.setImageBitmap(bm);
                            qrView.setVisibility(View.VISIBLE);
                            qrHint.setVisibility(View.VISIBLE);
                        }
                    });
                    while (!srv.isClosed()) { Socket c = srv.accept(); serve(c); }
                } catch (Exception e) { }
            }
        }).start();
    }

    void serve(Socket c) {
        try {
            c.setSoTimeout(3000);
            BufferedReader r = new BufferedReader(new InputStreamReader(c.getInputStream(), "UTF-8"));
            String line = r.readLine();
            String body = "";
            int status = 404;
            String base = "GET /t/" + tok;
            if (line != null && line.startsWith(base + "/set?code=")) {
                String raw = line.substring((base + "/set?code=").length());
                int sp = raw.indexOf(' ');
                if (sp >= 0) raw = raw.substring(0, sp);
                final String code = URLDecoder.decode(raw, "UTF-8").trim().toUpperCase();
                if (code.length() >= 12 && code.length() <= 24) {
                    status = 204;
                    runOnUiThread(new Runnable() {
                        public void run() { box.setText(code); go(code); }
                    });
                } else status = 400;
            } else if (line != null && line.startsWith(base + " ")) {
                status = 200;
                body = PAGE;
            }
            byte[] bd = body.getBytes("UTF-8");
            OutputStream o = c.getOutputStream();
            o.write(("HTTP/1.1 " + status + " X\r\nContent-Type: text/html; charset=utf-8\r\nContent-Length: " + bd.length + "\r\nConnection: close\r\n\r\n").getBytes("UTF-8"));
            o.write(bd);
            o.flush();
        } catch (Exception e) {
        } finally {
            try { c.close(); } catch (Exception e) { }
        }
    }

    @Override
    protected void onDestroy() {
        super.onDestroy();
        try { if (srv != null) srv.close(); } catch (Exception e) { }
    }

    void show(String s, int color) {
        msg.setText(s);
        msg.setTextColor(color);
    }

    void go(String code) {
        if (code.length() < 12) {
            show("أدخل الكود كاملاً", ERR);
            return;
        }
        btn.setEnabled(false);
        show("جارٍ التحقق...", DIM);
        LicenseManager.check(this, code, new LicenseManager.Callback() {
            public void done(final boolean ok, final String err) {
                runOnUiThread(new Runnable() {
                    public void run() {
                        if (ok) {
                            next();
                        } else {
                            btn.setEnabled(true);
                            show(arabic(err), ERR);
                            box.setVisibility(View.VISIBLE);
                            btn.setVisibility(View.VISIBLE);
                            box.requestFocus();
                        }
                    }
                });
            }
        });
    }

    String arabic(String e) {
        if ("invalid".equals(e)) return "الكود غير صحيح";
        if ("other_device".equals(e)) return "هذا الكود مستخدم على جهاز آخر";
        if ("expired".equals(e)) return "انتهى الاشتراك";
        return "تعذّر الاتصال بالخادم، تحقق من الإنترنت";
    }

    void next() {
        Intent n = getIntent().getParcelableExtra("next");
        if (n == null) n = new Intent();
        n.setClass(this, MainActivity.class);
        n.putExtra("lic_ok", true);
        startActivity(n);
        finish();
    }
}
