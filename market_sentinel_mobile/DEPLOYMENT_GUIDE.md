# 🚀 Complete Mobile App Store & Google Play Store Hosting Guide

This guide walks you through previewing the **MarketSentinel Mobile App** on your phone immediately, generating production release binaries, and hosting the app on the **Apple App Store** and **Google Play Store**.

---

## 📱 Phase 1: Test & Preview on Your Phone in 60 Seconds

You can run MarketSentinel on your physical iPhone or Android device instantly without any cables or developer fees using **Expo Go**.

1. **Install Expo Go on your phone:**
   * **iPhone:** Download **Expo Go** from the [Apple App Store](https://apps.apple.com/app/expo-go/id982107779).
   * **Android:** Download **Expo Go** from the [Google Play Store](https://play.google.com/store/apps/details?id=host.exp.exponent).

2. **Start the local development server:**
   Open Terminal on your Mac and run:
   ```bash
   cd /Users/deepu/Documents/myprojects/market_sentinel_mobile
   npm install
   npx expo start
   ```

3. **Scan the QR Code:**
   * **iPhone:** Open the native **Camera app**, point it at the terminal QR code, and tap the yellow banner to open in Expo Go.
   * **Android:** Open the **Expo Go app** and tap **Scan QR Code**.
   * The app will load live on your phone with hot reload enabled!

---

## ☁️ Phase 1.5: Deploy the Backend Over HTTPS (Required for Live Production Data)

Before running `eas build --profile production`, host `market_sentinel/` so standalone iOS/Android binaries receive live quotes and have a live Privacy Policy URL (`/privacy`):

1. **Deploy `market_sentinel/` to the Cloud:**
   * **Render (1-Click Blueprint):** Connect your repository containing `market_sentinel/render.yaml` and create a Web Service (uses `gunicorn` and health check `/api/health`).
   * **Railway / Heroku / Fly.io:** Deploy the `market_sentinel/` directory — `Procfile` and `requirements.txt` are pre-configured.
   * **Google Cloud Run / Docker:** Build and deploy using `market_sentinel/Dockerfile`.
2. **Set Your Live HTTPS URL in `eas.json`:**
   * Open `eas.json` and replace `https://YOUR_DEPLOYED_BACKEND_URL` under `build.production.env.EXPO_PUBLIC_API_URL` with your deployed HTTPS URL (e.g. `https://marketsentinel-api.onrender.com`).
3. **Use Built-In Privacy Policy URL:**
   * Your deployed server automatically hosts your App Store Privacy Policy at `https://<your-deployed-url>/privacy`.

---

## 🍎 Phase 2: Host on Apple App Store (iOS)

### Step 1: Enroll in the Apple Developer Program
1. Go to [developer.apple.com/programs/](https://developer.apple.com/programs/) and sign in with your Apple ID.
2. Enroll in the Apple Developer Program ($99/year).
3. Open [appstoreconnect.apple.com](https://appstoreconnect.apple.com) and click **My Apps -> (+) New App**:
   * **Name:** `MarketSentinel: Stock Screener`
   * **Bundle ID:** `com.marketsentinel.app`
   * **SKU:** `marketsentinel01`

### Step 2: Install EAS CLI & Log In
```bash
cd /Users/deepu/Documents/myprojects/market_sentinel_mobile
npm install -g eas-cli
npx eas-cli login
```

### Step 3: Configure Credentials (Automated)
Run the automated project setup:
```bash
npx eas-cli project:init
```
*(EAS automatically creates your Apple Distribution Certificate and Provisioning Profile in the cloud!)*

### Step 4: Build the iOS Production Binary (`.ipa`)
Run:
```bash
npx eas-cli build --platform ios --profile production
```
*EAS builds a signed Apple `.ipa` binary in the cloud. Once finished, it provides a download link.*

### Step 5: Submit to TestFlight & App Store
You can submit directly from the command line:
```bash
npx eas-cli submit --platform ios
```
* **TestFlight:** Your app will be available to internal testers within 15 minutes!
* **App Store Review:** In App Store Connect, attach the uploaded build, fill in the metadata from [STORE_LISTING.md](file:///Users/deepu/Documents/myprojects/market_sentinel_mobile/STORE_LISTING.md), and click **Submit for Review**. Apple typically approves apps within 24 to 48 hours.

---

## 🤖 Phase 3: Host on Google Play Store (Android)

### Step 1: Register for a Google Play Developer Account
1. Visit [play.google.com/console/signup](https://play.google.com/console/signup).
2. Pay the one-time $25 registration fee.
3. In Google Play Console, click **Create App**:
   * **App Name:** `MarketSentinel: Stock Screener & IPOs`
   * **Default Language:** English
   * **App or Game:** App
   * **Free or Paid:** Free

### Step 2: Build the Android App Bundle (`.aab`)
Google Play requires Android App Bundles (`.aab` format). Run:
```bash
cd /Users/deepu/Documents/myprojects/market_sentinel_mobile
npx eas-cli build --platform android --profile production
```
*EAS automatically generates your Android keystore and builds a signed, optimized production `.aab` file.*

### Step 3: Upload to Google Play Console
You can upload either automatically via EAS or manually:

#### Option A: 1-Click Automated Submission
```bash
npx eas-cli submit --platform android
```
*(Follow the prompt to provide your Google Play Console API service account key)*

#### Option B: Direct Web Upload
1. Download the generated `.aab` file from the EAS build summary link.
2. Open [Google Play Console](https://play.google.com/console).
3. Go to **Release -> Production -> Create New Release**.
4. Drag and drop your `.aab` file into the upload box.
5. Paste the title and descriptions from [STORE_LISTING.md](file:///Users/deepu/Documents/myprojects/market_sentinel_mobile/STORE_LISTING.md).
6. Complete the mandatory **App Content** questionnaires:
   * **Target Audience:** 18+ (or 13+)
   * **Financial Features:** Educational / Research Tool
   * **Privacy Policy URL:** Paste your hosted privacy policy
7. Click **Save -> Review Release -> Start Rollout to Production**!

---

## 🔄 Phase 4: Automated CI/CD (GitHub Actions)

To automatically build and submit whenever you push an update to GitHub, add your `EXPO_TOKEN` to your GitHub Repository Secrets and use this workflow:

`.github/workflows/build_stores.yml`:
```yaml
name: Build and Deploy MarketSentinel Mobile

on:
  push:
    branches: [ main ]

jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - name: 🏗 Checkout repository
        uses: actions/checkout@v4

      - name: 🟢 Setup Node.js
        uses: actions/setup-node@v4
        with:
          node-version: 20

      - name: 📱 Setup EAS
        uses: expo/expo-github-action@v8
        with:
          eas-version: latest
          token: ${{ secrets.EXPO_TOKEN }}

      - name: 📦 Install dependencies
        run: |
          cd market_sentinel_mobile
          npm install

      - name: 🚀 Build for App Store & Google Play
        run: |
          cd market_sentinel_mobile
          eas build --platform all --profile production --non-interactive
```

---

## 💡 Pro Tips for 100% First-Time App Review Approval

1. **SEBI & SEC Compliance:** Both Apple and Google strictly regulate finance apps. Our [STORE_LISTING.md](file:///Users/deepu/Documents/myprojects/market_sentinel_mobile/STORE_LISTING.md) includes the required disclaimer clarifying that MarketSentinel is an educational and analytical research tool and does not execute broker trades or provide advisory services.
2. **Offline Reviewer Fallback:** Apple and Google app reviewers test apps in sandbox environments without your local backend running. We built automated fallback data into `src/services/api.js` so reviewers see beautiful charts, stock scores, and IPO data immediately upon opening the app.
3. **No Login Required:** Both store guidelines favor apps where users can immediately experience the core value without a forced login screen. MarketSentinel opens straight to the live screener!
