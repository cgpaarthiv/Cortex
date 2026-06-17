@echo off
echo ============================================
echo  Cortex - Setup
echo ============================================
echo.

echo [1/2] Installing backend dependencies...
pip install -r backend\requirements.txt
if errorlevel 1 (
    echo ERROR: Backend install failed. Make sure Python and pip are available.
    pause
    exit /b 1
)

echo.
echo [2/2] Installing frontend dependencies...
pip install -r frontend\requirements.txt
if errorlevel 1 (
    echo ERROR: Frontend install failed.
    pause
    exit /b 1
)

echo.
echo ============================================
echo  Setup complete!
echo ============================================
echo.
echo Next steps:
echo  1. Edit backend\.agent_config.json and set your model:
echo     - For Ollama (local, free): set "active_model": "local" (Ollama must be running)
echo     - For Groq (free API):      set "active_model": "groq"  and add "groq_api_key"
echo     - For Claude:               set "active_model": "claude" and add "anthropic_api_key"
echo     - For Gemini:               set "active_model": "gemini" and add "gemini_api_key"
echo.
echo  2. (Optional) For email via SMTP: fill in the "smtp" section in .agent_config.json
echo.
echo  3. Run:  python launch.py
echo.
pause
