# LINE Bot 智慧名片管家

一個功能完整的 LINE Bot 應用程式，可以智慧辨識名片、管理聯絡人資訊，並支援多種儲存方案與 LLM 後端。

## 🙏 致謝與專案緣起

本專案基於 [kkdai/linebot-namecard-python](https://github.com/kkdai/linebot-namecard-python) 進行大幅改進與擴充，新增了彈性的儲存架構、OpenAI 相容 LLM 介面、LIFF 分享功能等多項特性。

## ✨ 核心功能

### 🎯 智慧名片辨識
- 使用 OpenAI 相容 API（預設 Gemini 2.0 Flash）自動解析名片圖片
- 自動提取：姓名、職稱、公司、電話、Email、地址等資訊
- 支援自訂 LLM API Base URL，可接入 OpenAI、Azure OpenAI、或其他相容服務

### 💾 彈性儲存架構
**資料庫選項**（`DATA_STORAGE_MODE`）：
- **SQLite**（預設）：輕量級本機資料庫，適合開發測試
- **Firebase Realtime Database**：雲端同步，適合正式環境

**圖片儲存選項**（`IMAGE_STORAGE_MODE`）：
- `0` - 不儲存原始圖片
- `1` - 本機檔案系統（預設，含靜態檔案服務）
- `2` - Firebase Storage（GCS）
- `3` - Cloudflare R2（S3 相容）
- `4` - AWS S3
- `5` - Google Cloud Storage（自訂 bucket）

### 📱 互動式管理
- **記事功能**：為每張名片添加備忘錄
- **即時編輯**：直接在 LINE 對話中修改欄位
- **關鍵字搜尋**：快速查找特定名片
- **統計資訊**：查看名片總數與管理狀態

### 📥 vCard QR Code
- 自動生成 vCard 格式 QR Code
- iPhone/Android 原生支援掃描加入通訊錄
- 雲端儲存模式下提供公開 URL

### 🔗 LIFF 分享功能
- 支援 LINE LIFF 前端整合
- 提供 REST API 讀取名片資料
- 可選 API Token 保護機制
- CORS 設定彈性配置

### 🤖 簡易指令
- `list` - 列出所有名片
- `remove` - 清除重複資料
- `test` - 產生測試名片
- `stats` - 顯示統計資訊


## 📱 QR Code 名片匯入功能

### 使用流程

1. **上傳名片圖片** → LLM 自動辨識資訊
2. **查看名片** → LINE 顯示精美的 Flex Message
3. **點擊「📥 加入通訊錄」** → Bot 生成 QR Code
4. **掃描 QR Code** → 手機相機自動識別
5. **加入聯絡人** → 一鍵完成匯入 ✅

### 技術實作

- **vCard 3.0 標準**：iPhone/Android 原生支援
- **自動編碼**：處理特殊字元，確保資料正確
- **雲端儲存**：QR Code 上傳至 Firebase Storage（公開 URL）
- **相容性**：支援 iPhone 相機、Android Google Lens、LINE 內建掃描器

### 注意事項

- SQLite 模式下，QR Code 功能受限（無公開 URL）
- 建議使用 Firebase Storage 或其他雲端儲存以獲得完整功能

### Firebase Storage 安全規則

```javascript
rules_version = '2';
service firebase.storage {
  match /b/{bucket}/o {
    match /{allPaths=**} {
      allow read: if true;   // 允許公開讀取
      allow write: if false; // 僅 Admin SDK 可寫入
    }
  }
}
```

## 🎨 LIFF 前端整合

專案提供簡易 LIFF 範例（`liff/index.html`），可實現名片分享功能。

### 設定步驟

1. **設定環境變數**：
   ```bash
   LIFF_URL=https://liff.line.me/{YOUR_LIFF_ID}
   LIFF_API_TOKEN=your_secret_token  # 選填，啟用 API 保護
   ```

2. **修改 LIFF 前端**：
   - 編輯 `liff/index.html`
   - 替換 `LIFF_ID` 為你的 LIFF App ID
   - 部署到任何 HTTPS 靜態網站

3. **LINE Developers 設定**：
   - 在同一個 Channel 下新增 LIFF App
   - Endpoint URL 設為你的靜態網站網址

### API 端點

```
GET /cards/{user_id}/{card_id}
```

**認證方式**（若設定 `LIFF_API_TOKEN`）：
- Header: `X-LIFF-API-TOKEN: your_token`
- Query: `?token=your_token`

**回應格式**：
```json
{
  "name": "王小明",
  "title": "資深工程師",
  "company": "科技公司",
  "email": "example@email.com",
  "phone": "+886-912-345-678",
  "address": "台北市信義區",
  "memo": "備註內容"
}
```

## 🛠️ 技術架構

- **後端框架**：FastAPI
- **LINE SDK**：line-bot-sdk 3.5.0
- **LLM 整合**：OpenAI 相容 API（預設 Gemini）
- **資料庫**：SQLite / Firebase Realtime Database
- **儲存服務**：本機 / Firebase Storage / GCS / S3 / R2
- **容器化**：Docker + Cloud Run

## 📝 開發指南

### 專案結構

```
app/
├── main.py              # FastAPI 主程式
├── config.py            # 環境變數設定
├── line_handlers.py     # LINE 事件處理
├── gemini_utils.py      # LLM API 整合
├── firebase_utils.py    # 資料庫操作
├── image_storage.py     # 圖片儲存邏輯
├── qrcode_utils.py      # QR Code 生成
├── flex_messages.py     # LINE Flex Message
└── utils.py             # 工具函式

liff/
└── index.html           # LIFF 前端範例
```

### 本機開發建議

1. 使用 SQLite 模式快速開發
2. 設定 `IMAGE_STORAGE_MODE=1`（本機儲存）
3. 測試完成後再切換至雲端儲存

### 除錯技巧

- 查看 Cloud Run 日誌：`gcloud run logs read --service linebot-namecard`
- 本機測試：使用 ngrok 或 localtunnel 建立公開 URL
- LINE Bot 測試：使用 LINE Developers Console 的 Messaging API 測試工具

## 📄 授權

本專案基於原作者的開源專案進行改進，感謝 [kkdai](https://github.com/kkdai) 的貢獻。

## 🤝 貢獻

歡迎提交 Issue 或 Pull Request！

## 📞 聯絡方式

如有問題或建議，請透過 GitHub Issues 聯繫。



## 🚀 部署方式

### 方案一：Google Cloud Run（推薦）

Cloud Run 提供 Serverless 彈性擴展，適合正式環境。

```bash
# 1. 建置並推送映像檔
gcloud builds submit --tag gcr.io/{PROJECT_ID}/linebot-namecard

# 2. 部署到 Cloud Run
gcloud run deploy linebot-namecard \
  --image gcr.io/{PROJECT_ID}/linebot-namecard \
  --platform managed \
  --region asia-east1 \
  --allow-unauthenticated \
  --set-env-vars "ChannelSecret=YOUR_SECRET,ChannelAccessToken=YOUR_TOKEN,LLM_API_KEY=YOUR_KEY,DATA_STORAGE_MODE=1,FIREBASE_URL=YOUR_FIREBASE_URL,FIREBASE_STORAGE_BUCKET=YOUR_BUCKET"
```

部署完成後會得到一個服務網址，將其設定為 LINE Bot Webhook URL。

### 方案二：Docker 本機執行

適合開發測試或自架伺服器。

```bash
# 建置映像
docker build -t linebot-namecard .

# 使用 .env 檔案啟動
docker run --env-file .env -p 8080:8080 linebot-namecard

# 持久化資料（SQLite + 本機圖片）
docker run --env-file .env -p 8080:8080 \
  -v $(pwd)/data:/app/data \
  linebot-namecard
```

### 方案三：本機開發

```bash
# 安裝依賴
pip install -r requirements.txt

# 啟動服務
uvicorn app.main:app --host 0.0.0.0 --port 8080

# 開發模式（自動重載）
uvicorn app.main:app --reload
```




## ⚙️ 環境變數設定

### 必要變數

| 變數名稱 | 說明 |
|---------|------|
| `ChannelSecret` | LINE Channel 的 Channel Secret |
| `ChannelAccessToken` | LINE Channel 的 Channel Access Token |
| `LLM_API_KEY` | LLM API 金鑰（支援 Gemini、OpenAI 等） |

### 資料庫設定

| 變數名稱 | 預設值 | 說明 |
|---------|--------|------|
| `DATA_STORAGE_MODE` | `0` | `0`=SQLite（本機）<br>`1`=Firebase |
| `SQLITE_PATH` | `data/app.db` | SQLite 資料庫檔案路徑 |
| `FIREBASE_URL` | - | Firebase Realtime Database URL<br>格式：`https://{project-id}-default-rtdb.firebaseio.com/` |

### 圖片儲存設定

| 變數名稱 | 預設值 | 說明 |
|---------|--------|------|
| `IMAGE_STORAGE_MODE` | `1` | `0`=不儲存<br>`1`=本機<br>`2`=Firebase Storage<br>`3`=Cloudflare R2<br>`4`=AWS S3<br>`5`=GCS 自訂 bucket |
| `IMAGE_LOCAL_DIR` | `data/uploads` | 本機儲存目錄 |
| `IMAGE_PUBLIC_BASE_URL` | - | 本機模式的公開網址前綴<br>例：`https://your-domain.com` |

### LLM 設定

| 變數名稱 | 預設值 | 說明 |
|---------|--------|------|
| `LLM_API_BASE` | - | 自訂 LLM API Base URL<br>留空使用官方端點 |
| `LLM_MODEL_TEXT` | `gemini-2.0-flash` | 文字模型名稱 |
| `LLM_MODEL_VISION` | `gemini-2.0-flash` | 視覺模型名稱 |
| `LLM_IMAGE_PROMPT` | - | 自訂名片解析提示詞 |

### Firebase 認證

| 變數名稱 | 說明 |
|---------|------|
| `FIREBASE_STORAGE_BUCKET` | Firebase Storage bucket 名稱<br>格式：`{project-id}.appspot.com` |
| `GOOGLE_APPLICATION_CREDENTIALS_JSON` | Firebase 服務帳戶金鑰（JSON 單行字串）<br>或使用 Application Default Credentials |

### 雲端儲存設定

**S3 / R2 相關**：
- `S3_BUCKET` - Bucket 名稱
- `S3_REGION` - AWS 區域
- `S3_ACCESS_KEY` - Access Key
- `S3_SECRET_KEY` - Secret Key  
- `S3_ENDPOINT_URL` - R2 必填，S3 留空

**GCS 自訂 Bucket**：
- `GCS_BUCKET` - Bucket 名稱
- `GCS_CREDENTIALS_JSON` - 服務帳戶金鑰（選填，可用 ADC）

### LIFF / API 設定

| 變數名稱 | 預設值 | 說明 |
|---------|--------|------|
| `LIFF_URL` | - | LIFF 應用網址（啟用分享按鈕） |
| `LIFF_API_TOKEN` | - | API 保護 Token（選填） |
| `CORS_ALLOW_ORIGINS` | `*` | 允許的 CORS 來源（逗號分隔） |

### 快速開始（.env 範例）

```bash
# 複製範例檔案
cp .env.example .env

# 編輯 .env 填入你的設定
# 最小配置（本機 SQLite + 本機圖片）
ChannelSecret=your_channel_secret
ChannelAccessToken=your_channel_access_token
LLM_API_KEY=your_gemini_api_key
```

