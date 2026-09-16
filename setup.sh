#!/bin/bash
set -e

echo "🎯 Устанавливаем Cold Outreach CRM..."

# Create venv if not exists
if [ ! -d "venv" ]; then
    python3 -m venv venv
    echo "✅ Создан virtualenv"
fi

source venv/bin/activate

# Install deps
pip install -q --upgrade pip
pip install -q -r requirements.txt
echo "✅ Зависимости установлены"

# Install Playwright browsers
python -m playwright install chromium --with-deps
echo "✅ Playwright Chromium установлен"

# Copy .env if not exists
if [ ! -f ".env" ]; then
    cp .env.example .env
    echo "✅ Создан .env (можно добавить GOOGLE_MAPS_API_KEY)"
fi

echo ""
echo "🚀 Запуск: ./run.sh"
