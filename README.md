# 🎰 Casino — Slot-Machine Watch Face für Wear OS 5+

![Casino – Slot Watch Face](store-assets/play-store/feature_graphic_1024x500.png)

Ein luxuriöses, interaktives **Casino-Spielautomaten-Watchface** („Einarmiger Bandit“) für runde **Wear OS 5+** Smartwatches auf Basis des **Watch Face Format v2**.

| Klassik Gold | Spin-Aktion | Karmesin Rubin | Always-On (AOD) |
| :---: | :---: | :---: | :---: |
| ![Klassik Gold](store-assets/play-store/wear-os/wear_01_classic_gold.png) | ![Spin-Aktion](store-assets/play-store/wear-os/wear_02_spin_action.png) | ![Karmesin Rubin](store-assets/play-store/wear-os/wear_03_crimson_ruby.png) | ![Always-On Display](store-assets/play-store/wear-os/wear_06_always_on_aod.png) |

| Smaragd Club | Mitternacht Platin |
| :---: | :---: |
| ![Smaragd Club](store-assets/play-store/wear-os/wear_04_emerald_club.png) | ![Mitternacht Platin](store-assets/play-store/wear-os/wear_05_midnight_platinum.png) |

## ✨ Features

- **Interaktiver 4-Walzen-Casino-Automat mit Echtzeit-Uhrzeit (`HH:MM`):**
  Tippe auf die Walzen bzw. den roten Hebel **oder wecke deine Uhr durch Armheben auf** — der verchromte 3D-Hebel zieht realistisch nach unten, alle 4 gewölbten Walzen wirbeln mit klassischen Symbolen (🍒 Kirschen, 7️⃣ Lucky Seven, 💎 Diamant, 🔔 Glocke, 🍀 Kleeblatt, ⭐ Stern) sowie **Schritte-** (👟) und **Akku-Symbolen** (🔋) los und rasten nacheinander von links nach rechts (`H1 → H2 → M1 → M2`) mit goldenem Einrast-Blitz auf die **exakte aktuelle Uhrzeit** ein (automatisch 12h/24h wie auf deiner Uhr; rein dekorative Animation ohne Glücksspiel oder Einsätze).
- **Schritte & Akku als Symbole und Live-Anzeigen:**
  - **Auf den Walzen:** Eigene Schritte- & Akku-Medaillons rollen beim Spin mit und bleiben in den gewölbten Randzonen der Walzen sichtbar.
  - **Untere Casino-Anzeigen („STEPS“ & „POWER“):** Gestochen scharfe Live-Anzeige für deinen Schrittzähler (`[STEP_COUNT]`) und Akkustand (`[BATTERY_PERCENT]%`, wechselt beim Laden automatisch auf das Blitz-Symbol).
  - **Äußere Lünetten-Bögen:** Unten links ein dynamischer Smaragd-Bogen für dein tägliches Schrittziel (`[STEP_PERCENT]`), unten rechts ein dynamischer Gold-Bogen für den Akkustand (wechselt bei ≤ 20 % auf Warn-Rot).
  - **Marquee-Krone & Datum:** Klassische Leuchtkugeln, „CASINO“-Plakette und aktuelles Datum (`DO 3. DEZ`).
- **Anpassbar direkt auf der Uhr** (Watchface gedrückt halten → *Anpassen*):
  - **4 Farbstile:** *Klassik Gold*, *Karmesin Rubin*, *Smaragd Club*, *Mitternacht Platin*
  - **Spin beim Aufwecken:** Ein / Aus (bei *Ein* spielt bei jedem Aufwecken/Armheben der volle Walzen-Spin; bei *Aus* kein Wake-Spin)
  - **Spin bei Minutenwechsel:** Ein / Aus (bei *Ein* spinnt der Automat im aktiven Display automatisch bei jedem Minutenwechsel über `ON_NEXT_MINUTE`; bei *Aus* wechselt die Uhrzeit ganz normal und lautlos weiter)
  - **Blinkender Doppelpunkt:** Ein / Aus (sanft pulsierender Gold-Doppelpunkt zwischen Stunden- und Minuten-Walzen)
  - **Dreh-Hinweis („TAP TO SPIN“):** Ein / Aus
- **Batterieschonendes Always-On Display (AOD):** Minimalistisches Gold-Wireframe der 4 Walzenfenster mit Uhrzeit, Datum, Schritten und Akku (< 4 MB Speicherbedarf).

### ℹ️ Technische Hinweise (Wear OS 5 Watch Face Format v2)

- **Jede Uhrzeit live (`00:00–23:59`, 12h/24h):**  
  Die **4 echten Live-Uhrzeit-Ziffern** (`<TimeText format="hh_10" / "hh_1" / "mm_10" / "mm_1">`) liegen direkt hinter den 4 Walzenfenstern. Die animierte WebP-Überlagerung zieht den Hebel, dreht alle 4 Walzen und blendet jedes Fenster beim Einrasten links-nach-rechts mit einem goldenen Lichtblitz transparent aus — so wird immer jede beliebige Uhrzeit exakt und in Echtzeit angezeigt.
- **Sparsames RAM-Budget:**  
  4 abwechslungsreiche Spin-Varianten (`spin_jackpot_gold`, `spin_lucky_seven`, `spin_diamond_rush`, `spin_cherry_blitz`, je 34 Frames in nativer 1:1-Auflösung `386 × 160 px`) belegen zusammen nur rund **35,4 MB RAM** aktiv (und **3,8 MB** im AOD) — weit unter dem strengen **100-MB-Limit** von Wear OS 5 (`memory-footprint.jar`).
- **WFF-v2-Details (`hasCode="false"`):**
  - Da WFF keinen eigenen Live-Code erlaubt, bremst jede Walze mit schnellen Symbolen ab und geht über einen kurzen goldenen Einrast-Blitz in die echte Ziffer darunter über.
  - Das Abspielen (`play="ON_VISIBLE TAP ON_NEXT_MINUTE"`) funktioniert gleichzeitig beim **Tippen, beim Aufwecken UND beim Minutenwechsel** (jeweils getrennt ein-/ausschaltbar); der Wechsel auf die nächste der 4 Symbol-Reihenfolgen (`change="TAP"`) erfolgt wie in WFF v2 vorgegeben beim Tippen.

---

## 🛠️ Bauen (APK & AAB erstellen)

Voraussetzungen: **JDK 17/21**, **Android SDK (API 34)** und **Gradle 8.8+** (oder Android Studio).

```bash
# Optional: Grafiken, App-Icons & 4-Walzen-Spin-Animationen neu generieren (Python 3 + Pillow)
python3 scripts/generate_assets.py

# Optional: Store-Screenshots & Funktionsgrafik neu generieren
python3 scripts/generate_store_assets.py

# Release-APK & AAB bauen
ANDROID_HOME=/path/to/android-sdk gradle assembleRelease bundleRelease
```

Die fertigen Pakete liegen anschließend unter:
```text
watchface/build/outputs/apk/release/watchface-release.apk
watchface/build/outputs/bundle/release/watchface-release.aab
```

---

## ⌚ Installation auf einer Wear-OS-5-Smartwatch (WLAN-Debugging / ADB)

Da Wear OS 5 zwingend das deklarative **Watch Face Format (WFF)** nutzt, setzt dieses Projekt auf `hasCode="false"` und WFF v2.

1. **Entwickleroptionen auf der Uhr aktivieren:**
   *Einstellungen → Info zur Uhr → Softwareinformationen → 7× auf „Softwareversion“ tippen.*
2. **WLAN-Debugging aktivieren:**
   *Einstellungen → Entwickleroptionen → ADB-Debugging aktivieren → Drahtloses Debugging aktivieren.*
3. **Uhr per ADB koppeln & verbinden** (PC und Uhr im selben WLAN):
   ```bash
   # Einmalig koppeln (IP & Kopplungs-Port/Code aus „Neues Gerät koppeln“ auf der Uhr):
   adb pair <WATCH_IP>:<PAIR_PORT>

   # Verbinden (IP & Haupt-Port aus dem Drahtlos-Debugging-Menü):
   adb connect <WATCH_IP>:<CONNECT_PORT>

   # Watchface installieren:
   adb install -r watchface/build/outputs/apk/release/watchface-release.apk
   ```
4. **Watchface auswählen:**
   Auf dem Zifferblatt der Uhr lange gedrückt halten → ganz nach rechts wischen → **„Zifferblatt hinzufügen“** → **Casino** auswählen!

---

## 📂 Projektstruktur

```text
├── LICENSE                             # Alle Rechte vorbehalten (Christian / ChrisWorkGit)
├── scripts/
│   ├── generate_assets.py              # Erzeugt Spielautomaten-Gehäuse, Symbole, Icons, Vorschau & 4 WebP-Spins
│   ├── generate_store_assets.py        # Erzeugt Banner, 512px-Icon, Wear-OS- & Showcase-Screenshots
│   └── install_watch.sh                # Komfort-Skript für Build & ADB-Installation
├── store-assets/play-store/            # Funktionsgrafik, Wear-OS-Screenshots, Showcase-Karten & Texte (DE/EN)
├── watchface/
│   ├── build.gradle.kts                # Wear OS 5+ (minSdk/targetSdk 34) & Release-Signierung
│   └── src/main/
│       ├── AndroidManifest.xml         # WFF v2 Manifest (android:hasCode="false")
│       └── res/
│           ├── drawable/               # cabinet_bg.png, slot_idle.png, spin_*.webp, Icons, preview.png
│           ├── mipmap-*/               # App-Launcher-Icons (Adaptive + mdpi..xxxhdpi)
│           ├── raw/watchface.xml       # Komplette Watch Face Format v2 Definition
│           ├── values/ & values-de/    # Lokalisierung (Englisch & Deutsch)
│           └── xml/watch_face_info.xml # Vorschau- & Editor-Metadaten
└── .github/workflows/
    └── build-watchface.yml             # CI: WFF-Validierung, Signierung, APK/AAB-Build & Releases
```

## 📄 Lizenz

Alle Rechte vorbehalten — siehe [LICENSE](LICENSE).
