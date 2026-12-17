p = "androidtv/app/src/main/java/app/stremioorigin/tv/LicenseActivity.java"
open(p, "w", encoding="utf-8").write(r'''package app.stremioorigin.tv;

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
''')
print("تم")