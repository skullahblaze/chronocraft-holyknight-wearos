# ChronoCraft: Holy Knight — Native Wear OS Watch Face Project

A native **Wear OS 5+ Watch Face Format (WFF v2)** project featuring custom **Holy Knight** watch faces with a breathing purple aura glow, forged sword-blade analog hands, customizable complications, WFF v2 preset flavors, and low-power Always-On Display (AOD) variants.

## Included Watch Face Styles (Configurable on Watch or Companion App)

1. **Paladin Relic (Analog)** — Forged darksteel Gothic cathedral rose-window dial, Roman cathedral indices (`XII`, `III`, `IX`), forged broadsword hour hand, consecrated lance minute hand, sweeping cross-staff second hand, and a breathing purple holy aura glow.
2. **Templar Aegis (Digital HUD)** — Armored Gothic visor framing a glowing digital clock with an outer violet bloom, live seconds progress bezel arc, and three customizable knight-crest complication slots.
3. **Chronograph Pro (Analog)** — Classic dark tachymeter dial paired with the customizable analog hands and complication crests.

## Customization Options (Watch Face Editor)

- **Watch Face Style**: Paladin Relic / Templar Aegis / Chronograph Pro
- **Aura & Accent Glow**: Amethyst Holy Aura (`#A855F7`, default), Sanctified Violet (`#9333EA`), Celestial Gold, Crimson Oath, Glacier Steel
- **Purple Holy Aura Glow**: Toggle breathing purple radiance on/off (automatically turns off in Ambient/AOD mode to stay well under Wear OS power & memory budgets)
- **Sweep Second Hand**: Toggle smooth 15Hz mechanical sweep second hand
- **3 Complication Slots**: Left Wing Crest (`STEP_COUNT`), Bottom Sanctum Shield (`DAY_AND_DATE`), Right Wing Crest (`WATCH_BATTERY`) — all user-customizable
- **WFF v2 Preset Flavors**: *Sanctified Paladin*, *Templar Vanguard*, *Obsidian Chronograph*

## Project Structure

- `app/src/main/AndroidManifest.xml` — Resource-only WFF v2 manifest (`android:hasCode="false"`, `com.google.wear.watchface.format.version = 2`, `standalone = true`)
- `app/src/main/res/xml/watch_face_info.xml` — Picker preview, editability, and Flavors metadata
- `app/src/main/res/raw/watchface.xml` — Complete declarative Watch Face Format v2 scene, user configurations, flavors, complications, and AOD variants
- `app/src/main/res/drawable/` — 4x-supersampled PNG dials, tintable aura glow overlays, sword hands, AOD outlines, and 450×450 circular picker preview
- `scripts/generate_assets.py` — Regenerates all PNG drawables cleanly via Pillow
- `scripts/build_apk.sh` — Builds and signs a debug Wear OS `.apk` directly via Android SDK (`aapt2` + `zipalign` + `apksigner`)

## Build & Install on a Wear OS Watch or Emulator

### Option 1: Fast Local SDK Build (No Internet Required)
```bash
python3 scripts/generate_assets.py
bash scripts/build_apk.sh
adb install -r build/apk/chronocraft-holyknight-debug.apk
```

### Option 2: Android Studio / Gradle (for Play Store `.aab` Bundle)
Open `chronocraft-wearos/` in Android Studio (Ladybug or newer) or run:
```bash
gradle assembleDebug   # Debug APK
gradle bundleRelease   # Signed AAB for Google Play
```

### Activate on Wear OS Emulator / Device via ADB
```bash
adb shell am broadcast -a com.google.android.wearable.app.DEBUG_SURFACE \
  --es operation set-watchface \
  --ecn component com.chronocraft.holyknight.watchface/androidx.wear.watchface.WatchFaceService
```
*(Or long-press the watch face on your Wear OS device/emulator → **Add watch face** → select **ChronoCraft: Holy Knight**.)*
