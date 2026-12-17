package app.stremioorigin.tv;

import android.app.Activity;
import android.content.Intent;
import android.graphics.Color;
import android.os.Bundle;
import android.text.InputType;
import android.view.Gravity;
import android.view.View;
import android.widget.Button;
import android.widget.EditText;
import android.widget.LinearLayout;
import android.widget.TextView;

public class LicenseActivity extends Activity {
    EditText box;
    Button btn;
    TextView msg;

    @Override
    protected void onCreate(Bundle b) {
        super.onCreate(b);
        LinearLayout l = new LinearLayout(this);
        l.setOrientation(LinearLayout.VERTICAL);
        l.setGravity(Gravity.CENTER);
        l.setBackgroundColor(Color.BLACK);
        l.setPadding(80, 40, 80, 40);

        TextView t = new TextView(this);
        t.setText("تفعيل الاشتراك");
        t.setTextSize(32);
        t.setTextColor(Color.WHITE);
        t.setGravity(Gravity.CENTER);
        l.addView(t);

        box = new EditText(this);
        box.setHint("XXXX-XXXX-XXXX");
        box.setHintTextColor(Color.GRAY);
        box.setTextColor(Color.WHITE);
        box.setTextSize(26);
        box.setGravity(Gravity.CENTER);
        box.setSingleLine(true);
        box.setImeOptions(android.view.inputmethod.EditorInfo.IME_FLAG_NO_EXTRACT_UI);
        box.setInputType(InputType.TYPE_CLASS_TEXT
                | InputType.TYPE_TEXT_FLAG_CAP_CHARACTERS);
        l.addView(box, new LinearLayout.LayoutParams(700,
                LinearLayout.LayoutParams.WRAP_CONTENT));

        btn = new Button(this);
        btn.setText("تفعيل");
        btn.setOnClickListener(new View.OnClickListener() {
            public void onClick(View v) {
                go(box.getText().toString().trim().toUpperCase());
            }
        });
        l.addView(btn, new LinearLayout.LayoutParams(700,
                LinearLayout.LayoutParams.WRAP_CONTENT));

        msg = new TextView(this);
        msg.setTextSize(22);
        msg.setGravity(Gravity.CENTER);
        l.addView(msg);

        setContentView(l);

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
            show("أدخل الكود كاملاً", Color.RED);
            return;
        }
        btn.setEnabled(false);
        show("جارٍ التحقق...", Color.WHITE);
        LicenseManager.check(this, code, new LicenseManager.Callback() {
            public void done(final boolean ok, final String err) {
                runOnUiThread(new Runnable() {
                    public void run() {
                        if (ok) {
                            next();
                        } else {
                            btn.setEnabled(true);
                            show(arabic(err), Color.RED);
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