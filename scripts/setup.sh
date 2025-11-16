#!/bin/bash
# Setup script for Playwright Framework

set -e

echo "🚀 Setting up Playwright Framework..."

# Check if uv is installed and add to PATH if needed
UV_FOUND=false
UV_PATH=""

# First, check if uv is already in PATH
if command -v uv &> /dev/null; then
    UV_FOUND=true
    UV_PATH=$(command -v uv)
    echo "✅ uv is installed and in PATH: $UV_PATH"
else
    # Check common installation locations
    if [ -f "$HOME/.local/bin/uv" ]; then
        UV_PATH="$HOME/.local/bin"
        export PATH="$UV_PATH:$PATH"
        UV_FOUND=true
        echo "✅ uv found in ~/.local/bin"
    elif [ -f "$HOME/.cargo/bin/uv" ]; then
        UV_PATH="$HOME/.cargo/bin"
        export PATH="$UV_PATH:$PATH"
        UV_FOUND=true
        echo "✅ uv found in ~/.cargo/bin"
    fi
fi

# Only install if not found anywhere
if [ "$UV_FOUND" = false ]; then
    echo "❌ uv is not installed. Installing uv..."
    curl -LsSf https://astral.sh/uv/install.sh | sh
    
    # Determine installation location
    if [ -f "$HOME/.local/bin/uv" ]; then
        UV_PATH="$HOME/.local/bin"
        export PATH="$UV_PATH:$PATH"
    elif [ -f "$HOME/.cargo/bin/uv" ]; then
        UV_PATH="$HOME/.cargo/bin"
        export PATH="$UV_PATH:$PATH"
    fi
    
    # Verify uv is now available
    if ! command -v uv &> /dev/null; then
        echo "⚠️  uv was installed but not found in PATH."
        exit 1
    fi
    echo "✅ uv installed successfully"
fi

# Ensure uv is available for the rest of the script
if [ -n "$UV_PATH" ] && [ "$UV_PATH" != "$(dirname $(command -v uv))" ]; then
    export PATH="$UV_PATH:$PATH"
fi

# Add uv to shell profile if not already there
if [ -n "$UV_PATH" ]; then
    SHELL_PROFILE=""
    # Detect the user's default shell
    USER_SHELL=$(basename "$SHELL" 2>/dev/null || echo "zsh")
    
    if [ "$USER_SHELL" = "zsh" ] || [ -f "$HOME/.zshrc" ]; then
        SHELL_PROFILE="$HOME/.zshrc"
    elif [ "$USER_SHELL" = "bash" ]; then
        if [ -f "$HOME/.bash_profile" ]; then
            SHELL_PROFILE="$HOME/.bash_profile"
        else
            SHELL_PROFILE="$HOME/.bashrc"
        fi
    else
        # Default to .zshrc if it exists, otherwise .bashrc
        if [ -f "$HOME/.zshrc" ]; then
            SHELL_PROFILE="$HOME/.zshrc"
        elif [ -f "$HOME/.bashrc" ]; then
            SHELL_PROFILE="$HOME/.bashrc"
        fi
    fi
    
    if [ -n "$SHELL_PROFILE" ] && [ -f "$SHELL_PROFILE" ]; then
        PATH_EXPORT="export PATH=\"$UV_PATH:\$PATH\""
        if ! grep -q "$UV_PATH" "$SHELL_PROFILE" 2>/dev/null; then
            echo ""
            echo "📝 Adding uv to PATH in $SHELL_PROFILE..."
            echo "" >> "$SHELL_PROFILE"
            echo "# Added by Playwright Framework setup script" >> "$SHELL_PROFILE"
            echo "$PATH_EXPORT" >> "$SHELL_PROFILE"
            echo "✅ Added to $SHELL_PROFILE"
            echo "⚠️  Please run: source $SHELL_PROFILE"
            echo "   Or restart your terminal for changes to take effect."
        else
            echo "✅ uv PATH already configured in $SHELL_PROFILE"
        fi
    fi
fi

# Check if dependencies are installed
echo "📦 Checking Python dependencies..."
if ! uv run python -c "import playwright; import pytest; import httpx" 2>/dev/null; then
    echo "📦 Installing Python dependencies..."
    if ! uv sync; then
        echo "❌ Failed to install Python dependencies"
        exit 1
    fi
    echo "✅ Python dependencies installed"
else
    echo "✅ Python dependencies already installed"
fi

# Check if Playwright browsers are installed
echo "🌐 Checking Playwright browsers..."
if ! uv run playwright --version >/dev/null 2>&1; then
    echo "❌ Playwright not found, installing dependencies first..."
    uv sync
fi

# Check if browsers are installed by trying to get chromium executable path
BROWSERS_INSTALLED=false
if uv run python -c "from playwright.sync_api import sync_playwright; p = sync_playwright().start(); import os; path = p.chromium.executable_path; print('installed' if os.path.exists(path) else 'not_installed'); p.stop()" 2>/dev/null | grep -q "installed"; then
    BROWSERS_INSTALLED=true
fi

if [ "$BROWSERS_INSTALLED" = false ]; then
    echo "🌐 Installing Playwright browsers (this may take a few minutes)..."
    if ! uv run playwright install; then
        echo "❌ Failed to install Playwright browsers"
        exit 1
    fi
    echo "✅ Playwright browsers installed"
else
    echo "✅ Playwright browsers already installed"
fi

# Create .env file if it doesn't exist
if [ ! -f .env ]; then
    echo "📝 Creating .env file..."
    cat > .env << EOF
# Browser Configuration
BROWSER=chromium
HEADLESS=true
SLOW_MO=0
TIMEOUT=30000

# Test Configuration
BASE_URL=https://example.com
SCREENSHOT_ON_FAILURE=true
VIDEO_ON_FAILURE=false

# API Configuration
API_BASE_URL=https://api.example.com
API_TIMEOUT=30
API_VERIFY_SSL=true

# Parallel Execution
WORKERS=1
EOF
    echo "✅ .env file created"
else
    echo "✅ .env file already exists"
fi

# Create necessary directories
echo "📁 Creating directories..."
mkdir -p screenshots videos reports

echo "✅ Setup complete!"
echo ""
echo "To run tests:"
echo "  uv run pytest"
echo ""
echo "To run tests in headed mode:"
echo "  HEADLESS=false uv run pytest"

