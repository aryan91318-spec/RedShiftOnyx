#!/usr/bin/env python3
"""RedShift changes for OnyxLauncher (LGPL-3.0, keep LICENSE and credits). Usage: python3 onyx_rebrand.py <source dir>"""
import pathlib, re, sys
MAIN = pathlib.Path(sys.argv[1]) / "app_onyxlauncher/src/main"
RES = MAIN / "res"

def edit(path, old, new):
    text = path.read_text(encoding="utf-8")
    if old not in text:
        sys.exit(f"not found in {path.name}: {old}")
    path.write_text(text.replace(old, new), encoding="utf-8")

# name
for f in RES.glob("values*/strings.xml"):
    t = f.read_text(encoding="utf-8")
    f.write_text(t.replace("Onyx Launcher", "RedShift Launcher").replace("Onyx Modpack", "RedShift Modpack"), encoding="utf-8")

# red theme instead of green / navy
for f in RES.glob("values*/colors.xml"):
    t = f.read_text(encoding="utf-8")
    for a, b in {"#00E676": "#FF1F2D", "#1DE9B6": "#FF5A63", "#0F172A": "#14080A", "#4CAF50": "#C4101C"}.items():
        t = t.replace(a, b)
    f.write_text(t, encoding="utf-8")

# logo
(RES / "drawable/rs_fg.xml").write_text(
    '<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="108dp" android:height="108dp" '
    'android:viewportWidth="108" android:viewportHeight="108">'
    '<path android:fillColor="#FF1F2D" android:pathData="M54,14L90,34V74L54,94L18,74V34Z"/>'
    '<path android:fillColor="#14080A" android:pathData="M54,24L81,39V69L54,84L27,69V39Z"/>'
    '<path android:fillColor="#FFFFFF" android:pathData="M60,32L38,58H52L47,77L72,49H57Z"/></vector>')
edit(MAIN / "AndroidManifest.xml", "@mipmap/ic_launcher_round", "@drawable/rs_fg")
edit(MAIN / "AndroidManifest.xml", "@mipmap/ic_launcher", "@drawable/rs_fg")

# lighter rendering on new installs
edit(MAIN / "java/com/cannon/onyxlauncher/prefs/LauncherPreferences.java",
     'getInt("resolutionRatio", findBestResolution(ctx, isDevicePowerful))',
     'getInt("resolutionRatio", Math.min(isDevicePowerful ? 85 : 70, findBestResolution(ctx, isDevicePowerful)))')

# completely new home screen: hero banner, tile grid, bottom play dock
def shape(fill, stroke, radius=18):
    return (f'<shape xmlns:android="http://schemas.android.com/apk/res/android">{fill}'
            f'<corners android:radius="{radius}dp"/><stroke android:width="1dp" android:color="{stroke}"/></shape>')

def ripple(fill, stroke):
    return ('<ripple xmlns:android="http://schemas.android.com/apk/res/android" android:color="#66FF1F2D">'
            '<item>' + shape(fill, stroke).replace(' xmlns:android="http://schemas.android.com/apk/res/android"', '')
            + '</item></ripple>')

def gradient(a, b, c):
    return f'<gradient android:angle="315" android:startColor="{a}" android:centerColor="{b}" android:endColor="{c}"/>'

D = RES / "drawable"
(D / "rs_screen.xml").write_text(shape(gradient("#22080C", "#0B0A0C", "#0B0A0C"), "#00000000", 0))
(D / "rs_banner.xml").write_text(shape(gradient("#FF2A36", "#8C0610", "#1A0709"), "#66FFFFFF", 24))
(D / "rs_tile.xml").write_text(ripple('<solid android:color="#17121A"/>', "#38262E"))
(D / "rs_hot.xml").write_text(ripple(gradient("#5A0C14", "#3A0A10", "#22080C"), "#FF3B47"))
(D / "rs_dock.xml").write_text(shape('<solid android:color="#161014"/>', "#4A2227", 24))

def tile(name, label, back="rs_tile"):
    return (f'<Button android:id="@+id/{name}" android:layout_width="0dp" android:layout_height="@dimen/_62sdp" '
            f'android:layout_weight="1" android:layout_margin="@dimen/_4sdp" android:background="@drawable/{back}" '
            f'android:text="{label}" android:textColor="#FFFFFF" android:textStyle="bold" '
            f'android:textSize="@dimen/_11ssp" android:stateListAnimator="@null"/>')

def row(a, b):
    return ('<LinearLayout android:layout_width="match_parent" android:layout_height="wrap_content" '
            f'android:orientation="horizontal">{a}{b}</LinearLayout>')

HERO = """<LinearLayout android:id="@+id/rs_title" android:layout_width="match_parent"
    android:layout_height="wrap_content" android:layout_margin="@dimen/_4sdp" android:padding="@dimen/_16sdp"
    android:gravity="center_horizontal" android:orientation="vertical" android:background="@drawable/rs_banner">
    <ImageView android:layout_width="@dimen/_62sdp" android:layout_height="@dimen/_62sdp"
        android:contentDescription="@null" android:src="@drawable/rs_fg"/>
    <TextView android:layout_width="wrap_content" android:layout_height="wrap_content" android:text="REDSHIFT"
        android:textColor="#FFFFFF" android:textSize="@dimen/_22ssp" android:textStyle="bold|italic"
        android:letterSpacing="0.2"/>
    <TextView android:layout_width="wrap_content" android:layout_height="wrap_content"
        android:text="LIGHT  \u2022  FAST  \u2022  YOURS" android:textColor="#FFD5D8" android:textSize="@dimen/_9ssp"/>
</LinearLayout>"""

GRID = (row(tile("rs_mods", "\U0001F9E9&#10;MODS &amp; PACKS", "rs_hot"), tile("rs_boost", "\u26A1&#10;FPS BOOST", "rs_hot"))
        + row(tile("custom_control_button", "\U0001F3AE&#10;CONTROLS"), tile("open_files_button", "\U0001F4C1&#10;FILES"))
        + row(tile("install_jar_button", "\U0001F4E6&#10;RUN .JAR"), tile("share_logs_button", "\U0001F4E4&#10;SHARE LOGS"))
        + row(tile("news_button", "\U0001F4D6&#10;WIKI"), tile("discord_button", "\U0001F4AC&#10;DISCORD")))

DOCK = """<LinearLayout android:layout_width="match_parent" android:layout_height="wrap_content"
    android:layout_margin="@dimen/_8sdp" android:padding="@dimen/_8sdp" android:orientation="vertical"
    android:background="@drawable/rs_dock">
    <LinearLayout android:layout_width="match_parent" android:layout_height="@dimen/_44sdp" android:orientation="horizontal">
        <com.kdt.mcgui.mcVersionSpinner android:id="@+id/mc_version_spinner" android:layout_width="0dp"
            android:layout_height="match_parent" android:layout_weight="1" android:background="@android:color/transparent"
            android:drawableEnd="@drawable/spinner_arrow" app:drawableEndSize="@dimen/padding_heavy"
            app:drawableStartIntegerScaling="true" app:drawableStartSize="@dimen/_36sdp"
            app:drawableEndPadding="@dimen/_1sdp"/>
        <ImageButton android:id="@+id/edit_profile_button" android:layout_width="@dimen/_44sdp"
            android:layout_height="match_parent" android:background="?android:attr/selectableItemBackground"
            android:src="@drawable/ic_edit_profile" android:contentDescription="@null"/>
    </LinearLayout>
    <com.kdt.mcgui.MineButton android:id="@+id/play_button" android:layout_width="match_parent"
        android:layout_height="@dimen/_52sdp" android:textAllCaps="true" android:text="@string/main_play"/>
</LinearLayout>"""

def scroll(body, size):
    return (f'<ScrollView {size}><LinearLayout android:layout_width="match_parent" android:layout_height="wrap_content" '
            f'android:padding="@dimen/_4sdp" android:orientation="vertical">{body}</LinearLayout></ScrollView>')

def screen(direction, body):
    return ('<?xml version="1.0" encoding="utf-8"?>\n<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android" '
            'xmlns:app="http://schemas.android.com/apk/res-auto" android:id="@+id/fragment_menu_main" '
            'android:layout_width="match_parent" android:layout_height="match_parent" '
            f'android:background="@drawable/rs_screen" android:orientation="{direction}">{body}</LinearLayout>\n')

FULL = 'android:layout_width="match_parent" android:layout_height="0dp" android:layout_weight="1"'
HALF = 'android:layout_width="0dp" android:layout_height="match_parent" android:layout_weight="1"'
(RES / "layout/fragment_launcher.xml").write_text(screen("vertical", scroll(HERO + GRID, FULL) + DOCK), encoding="utf-8")
(RES / "layout-land/fragment_launcher.xml").write_text(screen("horizontal",
    f'<LinearLayout {HALF} android:orientation="vertical">' + scroll(HERO, FULL) + DOCK + '</LinearLayout>'
    + scroll(GRID, HALF)), encoding="utf-8")

FRAGMENT = MAIN / "java/com/cannon/onyxlauncher/fragments/MainMenuFragment.java"

# FPS BOOST: writes light video settings into the selected profile's options.txt
edit(FRAGMENT, "private File getCurrentProfileDirectory() {", """private void boostFps() {
        try {
            File dir = getCurrentProfileDirectory();
            dir.mkdirs();
            File file = new File(dir, "options.txt");
            java.util.LinkedHashMap<String, String> options = new java.util.LinkedHashMap<>();
            if (file.exists()) {
                for (String line : java.nio.file.Files.readAllLines(file.toPath())) {
                    int colon = line.indexOf(':');
                    if (colon > 0) options.put(line.substring(0, colon), line.substring(colon + 1));
                }
            }
            String[][] light = {{"renderDistance", "4"}, {"simulationDistance", "5"}, {"particles", "2"},
                    {"fancyGraphics", "false"}, {"graphicsMode", "0"}, {"renderClouds", "false"},
                    {"entityShadows", "false"}, {"mipmapLevels", "0"}, {"enableVsync", "false"},
                    {"biomeBlendRadius", "0"}, {"maxFps", "60"}};
            for (String[] pair : light) options.put(pair[0], pair[1]);
            java.util.ArrayList<String> lines = new java.util.ArrayList<>();
            for (java.util.Map.Entry<String, String> e : options.entrySet()) lines.add(e.getKey() + ":" + e.getValue());
            java.nio.file.Files.write(file.toPath(), lines);
            android.widget.Toast.makeText(requireContext(), "FPS Boost applied to this profile",
                    android.widget.Toast.LENGTH_SHORT).show();
        } catch (Exception e) {
            android.widget.Toast.makeText(requireContext(), "Boost failed: " + e.getMessage(),
                    android.widget.Toast.LENGTH_LONG).show();
        }
    }

    private File getCurrentProfileDirectory() {""")

# short entrance animation and PLAY press effect, skipped on low-RAM phones
edit(FRAGMENT, "mNewsButton.setOnClickListener(",
     """view.findViewById(R.id.rs_boost).setOnClickListener(v -> boostFps());
        android.app.ActivityManager am = (android.app.ActivityManager)
                requireContext().getSystemService(android.content.Context.ACTIVITY_SERVICE);
        if (!am.isLowRamDevice()) {
            int[] ids = {R.id.rs_title, R.id.rs_mods, R.id.rs_boost, R.id.custom_control_button,
                    R.id.open_files_button, R.id.install_jar_button, R.id.share_logs_button,
                    R.id.news_button, R.id.discord_button};
            for (int i = 0; i < ids.length; i++) {
                View item = view.findViewById(ids[i]);
                item.setAlpha(0f);
                item.setScaleX(0.9f);
                item.setScaleY(0.9f);
                item.animate().alpha(1f).scaleX(1f).scaleY(1f).setStartDelay(i * 35L).setDuration(200).start();
            }
            view.findViewById(R.id.play_button).setOnTouchListener((v, event) -> {
                int action = event.getActionMasked();
                float scale = action == android.view.MotionEvent.ACTION_DOWN ? 0.96f : 1f;
                if (action != android.view.MotionEvent.ACTION_MOVE)
                    v.animate().scaleX(scale).scaleY(scale).setDuration(90).start();
                return false;
            });
        }
        mNewsButton.setOnClickListener(""")

print("RedShift changes applied")
