#!/usr/bin/env bash
# Quick launcher for MarketSentinel Mobile Development Server
set -e

DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
MOBILE_DIR="$DIR/market_sentinel_mobile"

# Load NVM node if available
if [ -s "$HOME/.nvm/nvm.sh" ]; then
    export NVM_DIR="$HOME/.nvm"
    [ -s "$NVM_DIR/nvm.sh" ] && \. "$NVM_DIR/nvm.sh"
fi

cd "$MOBILE_DIR"

if [ ! -d "node_modules/expo" ]; then
    echo "📦 Installing mobile app dependencies (first-time setup)..."
    npm install
    echo ""
fi

export EXPO_NO_TELEMETRY=1

if [ $# -eq 0 ] && ! npx expo whoami >/dev/null 2>&1; then
    echo "🔐 Expo Go on iOS (SDK 57+) requires signing in with a free Expo account on both your Mac and iPhone."
    echo "   (Create a free account at https://expo.dev/signup if you don't have one yet.)"
    echo ""
    read -r -p "Sign in now with 'npx expo login'? [Y/n]: " DO_LOGIN
    if [ "$DO_LOGIN" != "n" ] && [ "$DO_LOGIN" != "N" ]; then
        npx expo login
    fi
    echo ""
    echo "📱 Important: In Expo Go on your iPhone, tap the Profile icon (top-right) and sign in with the SAME account."
    echo ""
fi

echo "🚀 Starting MarketSentinel Mobile Development Server..."
echo "📱 Point your phone's camera at the QR code to load the app in Expo Go!"
echo ""
exec npx expo start -c "$@"
