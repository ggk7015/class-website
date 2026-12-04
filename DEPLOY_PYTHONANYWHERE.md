# PythonAnywhere 部署指南 (免費方案)

## 📋 部署前準備

### 1. 註冊 PythonAnywhere
- 前往 https://www.pythonanywhere.com/pricing/
- 選擇 **Beginner (免費)** 方案
- 用戶名建議: `ggk7015` (與 GitHub 一致)

### 2. 在 GitHub 產生 Secret Key
```bash
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

---

## 🚀 部署步驟

### 步驟 1: 開啟 Bash Console
在 PythonAnywhere Dashboard → **Consoles** → **Bash** → **Start a new console**

### 步驟 2: 克隆倉庫
```bash
git clone https://github.com/ggk7015/class-website.git
cd class-website/backend
```

### 步驟 3: 建立虛擬環境
```bash
python -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

### 步驟 4: 設定環境變數
```bash
cp .env.example .env
# 編輯 .env，填入 DJANGO_SECRET_KEY
nano .env
```

### 步驟 5: 執行資料庫遷移
```bash
python manage.py migrate --settings=config.settings.production
python manage.py collectstatic --noinput --settings=config.settings.production
```

### 步驟 6: 建立超級用戶 (可選)
```bash
python manage.py createsuperuser --settings=config.settings.production
```

### 步驟 7: 配置 Web App
在 **Web** 頁面 → **Add a new web app** → **Manual configuration** → **Python 3.10**

#### 原始碼路徑
- **Source code**: `/home/ggk7015/class-website/backend`
- **Working directory**: `/home/ggk7015/class-website/backend`

#### WSGI 設定檔
點擊 WSGI configuration file 鏈接，替換內容為：
```python
import os
import sys

path = '/home/ggk7015/class-website/backend'
if path not in sys.path:
    sys.path.insert(0, path)

venv_path = '/home/ggk7015/class-website/backend/venv/lib/python3.10/site-packages'
if venv_path not in sys.path:
    sys.path.insert(0, venv_path)

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings.production')

from django.core.wsgi import get_wsgi_application
application = get_wsgi_application()
```

#### 虛擬環境
- **Virtualenv**: `/home/ggk7015/class-website/backend/venv`

#### 靜態檔案
點擊 **Static files** 新增：
| URL | Directory |
|-----|-----------|
| `/static/` | `/home/ggk7015/class-website/backend/staticfiles` |

### 步驟 8: 重新載入 Web App
點擊綠色 **Reload** 按鈕

### 步驟 9: 測試 API
訪問：`https://ggk7015.pythonanywhere.com/api/accounts/register/` (應回傳 405 Method Not Allowed - 代表 API 正常運作)

---

## 🔧 常見問題

### Q: 收到 "DisallowedHost" 錯誤
**A**: 檢查 `production.py` 中的 `ALLOWED_HOSTS` 是否包含你的 PythonAnywhere 域名

### Q: 靜態檔案 404
**A**: 確認 `collectstatic` 已執行，且 Static files 設定正確

### Q: CORS 錯誤
**A**: 確認 `CORS_ALLOWED_ORIGINS` 包含 `https://ggk7015.github.io`

### Q: 資料庫遷移失敗
**A**: 確認 SQLite 檔案權限，或嘗試刪除 `db.sqlite3` 重新遷移

---

## 📝 更新部署

```bash
cd /home/ggk7015/class-website
git pull
cd backend
source venv/bin/activate
pip install -r requirements.txt
python manage.py migrate --settings=config.settings.production
python manage.py collectstatic --noinput --settings=config.settings.production
# 在 Web 頁面點擊 Reload
```

---

## 💡 免費方案限制

| 資源 | 限制 |
|------|------|
| CPU 秒數/天 | ~3600 秒 (足夠班級網站) |
| 檔案儲存 | 512 MB |
| MySQL | 可選 (免費方案含 1 個資料庫) |
| 自訂域名 | ✅ 支援 |
| HTTPS | ✅ 自動 |
| 程序常駐 | ❌ 可能需定期重啟 |

---

## 🔗 相關連結

- 前端: https://ggk7015.github.io/
- 後端 API: https://ggk7015.pythonanywhere.com/api/
- Django Admin: https://ggk7015.pythonanywhere.com/admin/
- PythonAnywhere 文檔: https://help.pythonanywhere.com/