import subprocess
import sys
import time

def run_project():
    print("🚀 Loyihani ishga tushirmoqdamiz...")
    
    # Start API
    print("📡 FastAPI Backend yuklanmoqda...")
    api_process = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "api.main:app", "--host", "0.0.0.0", "--port", "8000"],
        stdout=sys.stdout,
        stderr=sys.stderr
    )
    
    time.sleep(2) # Wait for API to start
    
    # Start Bot
    print("🤖 Telegram Bot yuklanmoqda...")
    bot_process = subprocess.Popen(
        [sys.executable, "-m", "bot.main"],
        stdout=sys.stdout,
        stderr=sys.stderr
    )
    
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n🛑 Loyiha to'xtatilmoqda...")
        api_process.terminate()
        bot_process.terminate()

if __name__ == "__main__":
    run_project()
