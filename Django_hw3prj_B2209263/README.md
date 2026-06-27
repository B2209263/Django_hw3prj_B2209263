# BMI 管理網站 (Django 5)

## 專案簡介與功能

本專案是一個使用 Django 5 與 Django REST Framework 建立的簡易 BMI 計算與紀錄管理網站，提供：

- 線上計算 BMI（前端以 JavaScript 呼叫後端 API）
- 自動將每次計算結果（身高、體重、BMI、時間）儲存到資料庫
- 以表格方式瀏覽歷史 BMI 紀錄
- 刪除單筆 BMI 紀錄
- 對 BMI 紀錄列表進行分頁顯示（每頁最多 10 筆）

## 專案檔案結構與說明

```text
django_bmi-mgt/
├─ manage.py                # Django 專案指令列入口
├─ db.sqlite3               # SQLite 資料庫檔（開發用）
├─ config/                  # 專案設定與入口
│  ├─ __init__.py
│  ├─ settings.py           # 本專案所有設定（apps、DB、模板、靜態檔案等）
│  ├─ urls.py               # 專案層級 URL 入口，include bmi_mgt.urls
│  ├─ wsgi.py               # WSGI 入口，用於傳統伺服器部署
│  └─ asgi.py               # ASGI 入口，用於 async/WS/WebSocket 伺服器
└─ bmi_mgt/                 # BMI 功能應用 (app)
   ├─ __init__.py
   ├─ models.py             # BMIRecord 模型：儲存單次 BMI 量測資料
   ├─ serializers.py        # BMICalcSerializer：驗證身高/體重的 API 輸入
   ├─ urls.py               # app 層級 URL：首頁、計算頁、管理頁、API 等
   ├─ views.py              # Web view 與 API view（計算 BMI、分頁、刪除紀錄）
   ├─ migrations/           # Django 自動產生的資料庫遷移檔
   └─ templates/            # HTML 模板
      ├─ base.html          # 共用版型（導覽列、Bootstrap、全站字體）
      ├─ home.html          # 首頁
      ├─ calc_bmi.html      # 計算 BMI 頁面（含前端 fetch 邏輯）
      └─ manage.html        # 管理 BMI 紀錄（表格 + 分頁 + 刪除）
```

## 開發環境與執行指令

### 1. 建立 / 啟用 Python 環境

建議使用虛擬環境（venv、conda 等），以下以 venv 為例：

```bash
python -m venv .venv
# Windows
.venv\\Scripts\\activate
```

### 2. 安裝相依套件

本專案已在 `requirements.txt` 列出主要依賴（Django、Django REST Framework 等），在新環境中只需要執行：

```bash
pip install -r requirements.txt
```

如需額外套件，請自行在 `requirements.txt` 補上後重新安裝。

### 3. 建立資料庫遷移並套用

```bash
python manage.py makemigrations bmi_mgt
python manage.py migrate
```

### 4. 啟動開發伺服器

```bash
python manage.py runserver
```

啟動後，預設可從瀏覽器開啟：

- 首頁：http://127.0.0.1:8000/
- 計算 BMI：http://127.0.0.1:8000/calc/
- 管理 BMI 紀錄：http://127.0.0.1:8000/manage/
- Django 管理後台：http://127.0.0.1:8000/admin/

（如需使用後台，請先建立超級使用者：`python manage.py createsuperuser`）

## 專案架構概觀

### Django 專案層

- [config/settings.py](config/settings.py)
  - 設定 INSTALLED_APPS：啟用 `bmi_mgt` 與 `rest_framework`。
  - 設定 TEMPLATES：將 `BASE_DIR / 'bmi_mgt' / 'templates'` 加入模板搜尋路徑。
  - 使用 SQLite3 做為開發資料庫。
- [config/urls.py](config/urls.py)
  - 將根路徑 `''` include 到 [bmi_mgt/urls.py](bmi_mgt/urls.py)。

### BMI 應用層

- [bmi_mgt/models.py](bmi_mgt/models.py)
  - `BMIRecord`：包含 `measured_at`、`height_cm`、`weight_kg`、`bmi_value` 欄位，並預設以時間由新到舊排序。
- [bmi_mgt/serializers.py](bmi_mgt/serializers.py)
  - `BMICalcSerializer`：驗證 API 輸入的身高、體重範圍與合理性。
- [bmi_mgt/views.py](bmi_mgt/views.py)
  - `home`：渲染首頁。
  - `calc_bmi_page`：顯示計算 BMI 的頁面，並設定 CSRF Cookie。
  - `manage_records`：查詢 BMIRecord、使用 `Paginator` 分頁，每頁 10 筆，渲染管理頁面。
  - `delete_record`：刪除單筆紀錄後重新導回管理頁。
  - `api_calc_bmi`：接收 JSON，驗證後計算 BMI、寫入資料庫並回傳 JSON 結果。
- [bmi_mgt/urls.py](bmi_mgt/urls.py)
  - 命名空間 `bmi_mgt`，對應：
    - `''` → `home`
    - `'calc/'` → `calc_bmi_page`
    - `'manage/'` → `manage_records`
    - `'records/<int:pk>/delete/'` → `delete_record`
    - `'api/calc-bmi/'` → `api_calc_bmi`

### 前端模板與版型

- [bmi_mgt/templates/base.html](bmi_mgt/templates/base.html)
  - 載入 Bootstrap 5、設定全站字體（中文標楷體、英文 Times New Roman）。
  - 導覽列：淺粉紅背景，左側顯示「BMI管理網站」品牌與三個導覽連結（首頁、計算 BMI、管理 BMI）。
- [bmi_mgt/templates/calc_bmi.html](bmi_mgt/templates/calc_bmi.html)
  - 提供身高/體重輸入表單。
  - 使用 `fetch` 呼叫 `bmi_mgt:api_calc_bmi`，顯示 BMI 與儲存時間。
- [bmi_mgt/templates/manage.html](bmi_mgt/templates/manage.html)
  - 以表格顯示 BMI 紀錄，支援刪除功能。
  - 底部顯示「第幾頁 / 共幾頁」與「前一頁 / 後一頁」按鈕。

## 主要跨元件功能的循序圖

以下以「前端計算 BMI 並儲存紀錄」為例，說明從瀏覽器到資料庫的呼叫流程（Mermaid 語法）：

```mermaid
sequenceDiagram
  autonumber
  participant U as 使用者
  participant B as 瀏覽器_calc_bmi
  participant V as View_api_calc_bmi
  participant S as 序列化器_BMICalcSerializer
  participant M as 模型_BMIRecord
  participant DB as 資料庫_SQLite

  U->>B: 輸入身高、體重並按「計算」
  B->>V: POST /api/calc-bmi/ {height_cm, weight_kg}
  V->>S: 建立 BMICalcSerializer(data)
  S-->>V: is_valid() 結果
  alt 驗證失敗
    V-->>B: 400 JSON {errors}
    B-->>U: 顯示錯誤訊息
  else 驗證成功
    V->>V: 使用 Decimal 計算 BMI
    V->>M: BMIRecord.objects.create(...)
    M->>DB: INSERT 新紀錄
    DB-->>M: 新紀錄已儲存
    M-->>V: 回傳 BMIRecord 實例
    V-->>B: 201 JSON {bmi, measured_at, ...}
    B-->>U: 顯示 BMI 與儲存時間
  end
```

## 單一功能流程圖示例：計算 BMI API

以下為 `api_calc_bmi` 函式的主要流程（Mermaid 流程圖）：

```mermaid
flowchart TD
  A[收到 POST /api-calc-bmi 請求]
  B[解析 JSON]
  C[解析失敗，回傳 400 Invalid JSON]
  D[解析成功，驗證欄位與範圍]
  E[驗證失敗，回傳 400 JSON errors]
  F[驗證成功，計算 BMI]
  G[寫入 BMIRecord]
  H[回傳 201 JSON 結果]

  A --> B
  B --> C
  B --> D
  D --> E
  D --> F
  F --> G
  G --> H
```

## 延伸方向

- 加入使用者登入機制，每位使用者只看到自己的 BMI 紀錄。
- 在管理頁面增加圖表（例如折線圖顯示 BMI 變化）。
- 將 CSS/JS 抽離為獨立的靜態檔案並進一步優化樣式。

如需我再幫你補上安裝需求檔 (requirements.txt)、Dockerfile 或更多圖示，也可以告訴我你希望的格式。