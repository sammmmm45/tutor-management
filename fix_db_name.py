import sqlite3

def fix_admin_name():
    db_path = 'app.db'
    
    try:
        # 連接資料庫
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # 查詢目前的狀態（確認是否真的是 'user' 資料表）
        # 注意：SQLAlchemy 預設資料表名稱通常是 'user'，如果您的不同，可能需要改為 'users'
        print("--- 更新前 ---")
        cursor.execute("SELECT id, username, name FROM user WHERE name = '管理者'")
        rows = cursor.fetchall()
        
        if not rows:
            print("找不到名稱為 '管理者' 的使用者。可能資料表名稱不同，或已經更改過。")
        else:
            for row in rows:
                print(f"找到使用者: ID={row[0]}, Username={row[1]}, Name={row[2]}")

            # 執行更新
            print("\n正在將 '管理者' 更新為 'Admin'...")
            cursor.execute("UPDATE user SET name = 'Admin' WHERE name = '管理者'")
            conn.commit()
            print(f"成功更新 {cursor.rowcount} 筆資料。")
            
    except sqlite3.OperationalError as e:
        print(f"資料庫錯誤 (可能是資料表名稱不對): {e}")
        # 如果失敗，嘗試檢查 tables
        try:
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
            tables = cursor.fetchall()
            print(f"目前的資料表有: {tables}")
        except:
            pass
            
    except Exception as e:
        print(f"發生錯誤: {e}")
        
    finally:
        if conn:
            conn.close()

if __name__ == "__main__":
    fix_admin_name()