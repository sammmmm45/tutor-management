import smtplib
import os
from dotenv import load_dotenv

# 強制重新載入 .env 檔案
load_dotenv(override=True)

def test_login():
    # 讀取環境變數
    email = os.environ.get('MAIL_USERNAME')
    password = os.environ.get('MAIL_PASSWORD')

    print("--- 診斷資訊 ---")
    print(f"讀取到的 Email: {email}")
    if password:
        print(f"讀取到的密碼: {password[:2]}****** (長度: {len(password)})")
    else:
        print("讀取到的密碼: None (尚未讀取到)")
    
    print("\n正在嘗試連線到 Gmail SMTP...")

    try:
        # 連線設定
        server = smtplib.SMTP('smtp.gmail.com', 587)
        server.ehlo()
        server.starttls()
        server.ehlo()
        
        # 登入測試
        server.login(email, password)
        print("✅ 登入成功！您的應用程式密碼是正確的。")
        server.quit()
        
    except smtplib.SMTPAuthenticationError:
        print("❌ 登入失敗 (535)：Google 拒絕了這組帳號密碼。")
        print("請檢查：")
        print("1. .env 檔案中的密碼是否貼錯？(不要有空格)")
        print("2. 是否開啟了兩步驟驗證並使用了 16 位數的應用程式密碼？")
    except Exception as e:
        print(f"❌ 發生其他錯誤: {e}")

if __name__ == "__main__":
    test_login()