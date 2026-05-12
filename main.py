import subprocess
import sys
import time

def run_project():
    print("🚀 Konsert Ticket System ishga tushmoqda...")
    
    # 1. FastAPI Backend (8000 portda)
    print("📡 FastAPI Backend yuklanmoqda (http://localhost:8000)...")
    api_process = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "api.main:app", "--host", "0.0.0.0", "--port", "8000"],
        stdout=sys.stdout,
        stderr=sys.stderr
    )
    
    time.sleep(2) # API start bo'lishini kutish
    
    # 2. Telegram Bot
    print("🤖 Telegram Bot yuklanmoqda...")
    bot_process = subprocess.Popen(
        [sys.executable, "-m", "bot.main"],
        stdout=sys.stdout,
        stderr=sys.stderr
    )
    
    print("\n✅ Loyiha ishga tushdi! (To'xtatish uchun: Ctrl+C)")
    
    try:
        while True:
            time.sleep(1)
            if api_process.poll() is not None or bot_process.poll() is not None:
                print("⚠️  Ba'zi modullar to'xtab qoldi. .env sozlamalarini tekshiring.")
                break
    except KeyboardInterrupt:
        print("\n🛑 Loyiha to'xtatilmoqda...")
        api_process.terminate()
        bot_process.terminate()

if __name__ == "__main__":
    run_project()
