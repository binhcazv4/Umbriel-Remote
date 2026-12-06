#!/usr/bin/env python3
"""Apply a small desktop overlay to the Enhanced MultiTouch Moonlight fork."""
import argparse, pathlib, re

OVERLAY = r'''
    // UMBRIEL_REMOTE_V01: desktop controls, no polling or background service.
    private void umbrielChord(int... keys) {
        if (!connected || conn == null) return;
        byte modifiers = 0;
        int sent = 0;
        try {
            for (int key : keys) {
                if (key == 0x5b) modifiers |= 8;
                if (key == 0x10) modifiers |= 1;
                conn.sendKeyboardInput((short)(0x8000 | key), (byte)3, modifiers, (byte)0);
                sent++;
            }
        } finally {
            for (int i = sent - 1; i >= 0; i--) {
                int key = keys[i];
                if (key == 0x5b) modifiers &= ~8;
                if (key == 0x10) modifiers &= ~1;
                conn.sendKeyboardInput((short)(0x8000 | key), (byte)4, modifiers, (byte)0);
            }
        }
    }

    private int umbrielDp(int value) {
        return Math.round(value * getResources().getDisplayMetrics().density);
    }

    private android.widget.TextView umbrielButton(String text, String description, Runnable action) {
        android.widget.TextView button = new android.widget.TextView(this);
        button.setText(text);
        button.setContentDescription(description);
        button.setGravity(android.view.Gravity.CENTER);
        button.setTextSize(13);
        button.setTextColor(0xffeeeeee);
        android.graphics.drawable.GradientDrawable bg = new android.graphics.drawable.GradientDrawable();
        bg.setColor(0xcc20252c);
        bg.setCornerRadius(umbrielDp(8));
        button.setBackground(bg);
        button.setFocusable(false);
        button.setOnClickListener(v -> action.run());
        return button;
    }

    private void installUmbrielToolbar() {
        android.widget.LinearLayout bar = new android.widget.LinearLayout(this);
        bar.setOrientation(android.widget.LinearLayout.VERTICAL);
        bar.setGravity(android.view.Gravity.CENTER_HORIZONTAL);
        android.widget.LinearLayout controls = new android.widget.LinearLayout(this);
        controls.setOrientation(android.widget.LinearLayout.VERTICAL);
        android.widget.TextView toggle = umbrielButton("≡", "Show or hide desktop controls", () -> {
            controls.setVisibility(controls.getVisibility() == View.VISIBLE ? View.GONE : View.VISIBLE);
        });
        bar.addView(toggle, new android.widget.LinearLayout.LayoutParams(umbrielDp(48), umbrielDp(40)));
        bar.addView(controls);
        String[] labels = {"Overview", "WS −", "WS +", "Apps", "Close", "Full", "Keys", "Esc"};
        Runnable[] actions = {
            () -> umbrielChord(0x5b, 0x4f),
            () -> umbrielChord(0x5b, 0x10, 0x76),
            () -> umbrielChord(0x5b, 0x10, 0x77),
            () -> umbrielChord(0x5b),
            () -> umbrielChord(0x5b, 0x51),
            () -> umbrielChord(0x5b, 0x46),
            () -> {
                if (!connected) return;
                streamView.requestFocus();
                android.view.inputmethod.InputMethodManager imm = (android.view.inputmethod.InputMethodManager)
                    getSystemService(android.content.Context.INPUT_METHOD_SERVICE);
                if (imm != null) imm.toggleSoftInput(android.view.inputmethod.InputMethodManager.SHOW_IMPLICIT, 0);
            },
            () -> umbrielChord(0x1b)
        };
        for (int i = 0; i < labels.length; i++) {
            android.widget.LinearLayout.LayoutParams p = new android.widget.LinearLayout.LayoutParams(umbrielDp(64), umbrielDp(36));
            p.topMargin = umbrielDp(3);
            controls.addView(umbrielButton(labels[i], labels[i], actions[i]), p);
        }
        android.widget.FrameLayout.LayoutParams p = new android.widget.FrameLayout.LayoutParams(
            android.view.ViewGroup.LayoutParams.WRAP_CONTENT, android.view.ViewGroup.LayoutParams.WRAP_CONTENT,
            android.view.Gravity.RIGHT | android.view.Gravity.CENTER_VERTICAL);
        p.rightMargin = umbrielDp(6);
        addContentView(bar, p);
    }
'''

def once(s, old, new):
    if s.count(old) != 1: raise ValueError(f'Expected exactly one anchor: {old!r}')
    return s.replace(old, new, 1)

def patch(root):
    base = root / 'app/src/main/java/com/limelight'
    game = base / 'Game.java'
    pref = base / 'preferences/PreferenceConfiguration.java'
    gradle = root / 'app/build.gradle'
    xml = root / 'app/src/main/res/xml/preferences.xml'
    files = {p:p.read_text() for p in (game,pref,gradle,xml)}
    if 'UMBRIEL_REMOTE_V01' in files[game]:
        print('Already patched; no changes.'); return
    g = once(files[game], 'streamView.getHolder().addCallback(this);', 'installUmbrielToolbar();\n        streamView.getHolder().addCallback(this);')
    pos = g.rfind('}')
    if pos < 0: raise ValueError('Game.java class closing brace not found')
    g = g[:pos] + OVERLAY + '\n' + g[pos:]
    p = files[pref]
    for name, old, new in [('DEFAULT_FPS','"60"','"30"'), ('DEFAULT_TOUCHSCREEN_TRACKPAD','true','false'), ('DEFAULT_USB_DRIVER','true','false'), ('DEFAULT_GAMEPAD_MOTION_SENSORS','true','false')]:
        pattern = rf'(\b{name}\s*=\s*){re.escape(old)}(\s*;)'
        p,n = re.subn(pattern, lambda m:m[1]+new+m[2],p)
        if n != 1: raise ValueError('Unexpected default: '+name)
    # Explicit settings defaults in XML, using the Java preference keys rather than guessing.
    x = files[xml]
    for name,value in [('FPS_PREF_STRING','30'),('TOUCHSCREEN_TRACKPAD_PREF_STRING','false'),('GAMEPAD_MOTION_SENSORS_PREF_STRING','false')]:
        m = re.search(rf'\b{name}\s*=\s*"([^"]+)"',p)
        if not m: raise ValueError('Missing preference key '+name)
        key=m[1]
        tagpat = rf'<[^<>]+android:key\s*=\s*"{re.escape(key)}"[^<>]*>'
        def adjust(m):
            tag=m[0]
            tag,n=re.subn(r'android:defaultValue\s*=\s*"[^"]*"',f'android:defaultValue="{value}"',tag)
            return tag if n else tag
        x=re.sub(tagpat,adjust,x)
    # Set default bitrate only if the user has not saved one; retain codec AUTO and fallback.
    p=once(p,'config.bitrate = getDefaultBitrate(context);','config.bitrate = 6000;')
    b=once(files[gradle], 'applicationId "com.limelight"','applicationId "org.umbrielremote.client"')
    b=once(b, 'resValue "string", "app_label", "Moonlight-搓屏砖家版"','resValue "string", "app_label", "Umbriel Remote"')
    # Validate every anchor before writing any file.
    for path,content in [(game,g),(pref,p),(gradle,b),(xml,x)]: path.write_text(content)
    print('Desktop patch applied. Review git diff before building.')

if __name__ == '__main__':
    parser=argparse.ArgumentParser(); parser.add_argument('repo',type=pathlib.Path)
    patch(parser.parse_args().repo)
