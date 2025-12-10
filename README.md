# LINE Bot 智慧名片管家

這是一個 LINE Bot 應用程式。這個機器人可以接收並處理文字與圖片訊息，從名片圖片中解析出聯絡人資訊




## ✨ 主要功能

*   **智慧名片辨識**：傳送名片圖片，Bot 使用 Gemini Pro Vision 解析姓名、職稱、公司、電話、Email 等資訊。
*   **資料儲存模式可切換**：`DATA_STORAGE_MODE` 支援本機 SQLite（預設）或 Firebase Realtime Database。
*   **原始圖片儲存選項**：可選不存、存本機（自帶靜態路徑）、Firebase Storage、GCS 自訂 bucket、Cloudflare R2、AWS S3。
*   **互動式資料管理**：
    *   **新增/修改記事**：為每張名片添加備忘錄。
    *   **即時編輯**：在 LINE 直接修改欄位。
    *   **關鍵字查詢**：輸入關鍵字快速找到相關名片。
*   **📥 一鍵加入通訊錄**：vCard QR Code（雲端儲存模式下提供公開 URL）。
*   **簡易指令互動**：
    *   `list`：列出資料庫中所有的名片。
    *   `remove`：清除重複的名片資料。
    *   `test`：產生一張測試用的名片。

## 📱 QR Code 名片匯入功能

### 功能特色

本專案整合了 **vCard QR Code** 生成功能，讓您可以將數位化的名片資料快速加入手機通訊錄，無需手動逐一輸入。

### 使用流程

1. **上傳名片圖片** → Gemini Pro Vision API 自動辨識
2. **查看名片資訊** → 在 LINE 中顯示精美的 Flex Message
3. **點擊「📥 加入通訊錄」按鈕**
4. **收到 QR Code 圖片** → Bot 自動生成並發送
5. **用手機相機掃描** → 系統自動識別 vCard 格式
6. **點擊「加入聯絡人」** → 完成匯入 ✅

### 技術實作

#### vCard 標準格式
- 使用 **vCard 3.0** 標準格式（iPhone/Android 原生支援）
- 包含完整資訊：姓名、職稱、公司、電話、Email、地址、備註
- 自動處理特殊字元轉義，確保資料正確性

#### QR Code 生成
- 使用 Python `qrcode` 套件生成 PNG 圖片
- 優化參數設定，確保手機相機可快速掃描
- 自動調整 QR Code 大小，適應不同資料量

#### Firebase Storage 整合
- QR Code 圖片自動上傳到 Firebase Storage
- 檔案路徑：`qrcodes/{user_id}/{card_id}.png`
- 圖片設為公開可讀取，透過 HTTPS URL 提供
- 使用 Firebase Admin SDK，安全且高效

### 技術架構

```
使用者上傳名片
    ↓
Gemini Vision API 辨識
    ↓
儲存到 Firebase Realtime Database
    ↓
點擊「加入通訊錄」按鈕
    ↓
生成 vCard 格式字串
    ↓
編碼為 QR Code (PNG)
    ↓
上傳到 Firebase Storage
    ↓
回傳圖片 URL 給使用者
    ↓
掃描加入通訊錄 ✅
```

### 相容性

| 平台 | 支援情況 | 說明 |
|------|---------|------|
| **iPhone** | ✅ 完整支援 | 相機 App 自動識別，直接提示「加入聯絡人」 |
| **Android** | ✅ 完整支援 | Google Lens 或相機掃描後可匯入 |
| **LINE 內建掃描器** | ✅ 支援 | 可正常掃描並開啟連結 |

## 🙏 致謝與分支說明

- 原始專案：[kkdai/linebot-namecard-python](https://github.com/kkdai/linebot-namecard-python)
- 本分支（「LINE 名片人」）：[tbdavid2019/line-bot-namecard](https://github.com/tbdavid2019/line-bot-namecard)。在此基礎上新增資料/圖片儲存模式切換、OpenAI 相容 LLM 介面、本機 SQLite 預設、可選多雲端存儲（Firebase Storage/GCS/S3/R2）、以及相關 Docker/環境變數調整。

### Firebase Storage 設定

#### Storage Rules 建議設定

為了確保安全性，建議使用以下 Firebase Storage Rules：

```javascript
rules_version = '2';

service firebase.storage {
  match /b/{bucket}/o {
    match /{allPaths=**} {
      allow read: if true;   // 允許公開讀取 QR Code
      allow write: if false; // 禁止客戶端寫入（只有 Admin SDK 能寫）
    }
  }
}
```

**為什麼這樣安全？**
- ✅ Cloud Run 使用 Firebase Admin SDK，擁有完整權限（繞過 Rules）
- ✅ QR Code 圖片可以被任何人透過 URL 讀取（符合需求）
- ✅ 禁止客戶端寫入，防止惡意上傳

## 🚀 部署與啟動

本專案已容器化，可部署到 Cloud Run，或直接用 Docker 本地啟動。

### Cloud Run

[Google Cloud Run](https://cloud.google.com/run) 提供 Serverless 的彈性與自動擴展能力。

1.  **打包成 Docker Image**：
    在您的開發環境中，確保已安裝 Docker。於專案根目錄下，執行以下指令將應用程式打包成一個 Docker image：
    ```bash
    # {PROJECT_ID} 是您的 GCP 專案 ID
    # {IMAGE_NAME} 是您為這個映像檔取的名稱 (例如：linebot-namecard)
    gcloud builds submit --tag gcr.io/{PROJECT_ID}/{IMAGE_NAME}
    ```
    這個指令會使用 GCP Cloud Build 自動打包並將映像檔推送到 Artifact Registry。

2.  **部署到 Cloud Run**：
    映像檔準備好後，執行以下指令將其部署到 Cloud Run：
    ```bash
    gcloud run deploy {IMAGE_NAME} \
      --image gcr.io/{PROJECT_ID}/{IMAGE_NAME} \
      --platform managed \
      --region asia-east1 \
      --allow-unauthenticated \
      --set-env-vars "ChannelSecret=YOUR_CHANNEL_SECRET,ChannelAccessToken=YOUR_CHANNEL_ACCESS_TOKEN,LLM_API_KEY=YOUR_LLM_API_KEY,DATA_STORAGE_MODE=1,FIREBASE_URL=YOUR_FIREBASE_URL,FIREBASE_STORAGE_BUCKET=YOUR_PROJECT_ID.appspot.com,GOOGLE_APPLICATION_CREDENTIALS_JSON=YOUR_FIREBASE_SERVICE_ACCOUNT_JSON"
    ```


部署成功後，GCP 會提供一個服務網址 (Service URL)，這就是您的 LINE Bot Webhook URL。


### 本地 Docker

```bash
# 建置映像
docker build -t linebot-namecard .

# 從 .env 匯入環境變數並啟動（預設 PORT=8080）
docker run --env-file .env -p 8080:8080 linebot-namecard

# 若使用本機 sqlite / 本機圖片儲存，建議掛載 data 目錄以持久化
docker run --env-file .env -p 8080:8080 \
  -v $(pwd)/data:/app/data \
  linebot-namecard
```
若不使用 `.env`，也可在 `docker run` 直接指定 `-e KEY=VALUE`。

## ⚙️ 設定與環境變數說明

在部署時，您需要設定以下環境變數，這是讓 Bot 正常運作的關鍵。本地開發可複製 `.env.example` 產生 `.env`（Docker/Cloud Run 仍用環境變數注入）：

```bash
cp .env.example .env
# 填入你的實際值後啟動
```

* `ChannelSecret`：**[必要]** LINE Channel 的 Channel secret。
* `ChannelAccessToken`：**[必要]** LINE Channel 的 Channel access token。
* `LLM_API_KEY`：**[必要]** 多模態 LLM 金鑰（預設支援 Gemini，可用 `LLM_API_BASE` 指向自訂端點）。
* `LLM_API_BASE`：選用，自訂 LLM API base URL。使用 `google.generativeai` 時留空或填主機（如 `https://generativelanguage.googleapis.com`），不要帶 `/v1beta/openai` 路徑；如需 OpenAI 相容服務，請依服務文件填寫 base URL。
* `LLM_MODEL_TEXT` / `LLM_MODEL_VISION`：選用，文字/多模態模型名稱（預設 `gemini-2.0-flash`）。
* `LLM_IMAGE_PROMPT`：選用，自訂圖片解析提示詞（預設為名片欄位解析）。
* `DATA_STORAGE_MODE`（名片資料庫）：`0` sqlite（預設）或 `1` firebase。
  * `0` sqlite：資料存本機 `SQLITE_PATH`（預設 `data/app.db`）。不需填 `FIREBASE_*`；QR Code 不會上傳公共網址，下載聯絡人功能會提示錯誤，適合本地測試。
  * `1` firebase：需要 `FIREBASE_URL`、`FIREBASE_STORAGE_BUCKET` 及 `GOOGLE_APPLICATION_CREDENTIALS_JSON` 等變數，正式環境建議使用。
* `SQLITE_PATH`：選用，自訂 SQLite 檔案路徑。
* `FIREBASE_URL`：Firebase Realtime Database 網址，格式通常是 `https://{your-project-id}-default-rtdb.firebaseio.com/`。
* `FIREBASE_STORAGE_BUCKET`：Firebase Storage bucket 名稱，格式 `{your-project-id}.appspot.com`（用於 QR Code / 圖片上傳）。
* `GOOGLE_APPLICATION_CREDENTIALS_JSON`：Firebase 服務帳戶金鑰 (JSON 單行字串)。
  1. 前往 Firebase 專案設定 -> `服務帳戶`。
  2. 點擊「產生新的私密金鑰」並下載 JSON 檔案。
  3. **將整個 JSON 檔案內容複製成單行**，在部署指令或 `.env` 中填入。

#### 儲存設定

* `DATA_STORAGE_MODE`（資料庫）：`0` sqlite（預設）、`1` firebase。
* `IMAGE_STORAGE_MODE`（原始圖片）：
  * `1` local filesystem（預設）：存到 `IMAGE_LOCAL_DIR`，由 `/uploads/...` 提供靜態檔案，對外請設定 `IMAGE_PUBLIC_BASE_URL`（例如 `https://your-domain.com`）。
  * `2` Firebase Storage（專案 GCS bucket）：需 `FIREBASE_STORAGE_BUCKET`，憑證同 `GOOGLE_APPLICATION_CREDENTIALS_JSON`/ADC。
  * `3` Cloudflare R2（S3-compatible）：需 `S3_*`，`S3_ENDPOINT_URL` 填 R2 endpoint。
  * `4` AWS S3：需 `S3_*`。
  * `5` Google Cloud Storage（自訂 GCS bucket）：需 `GCS_BUCKET`，可選 `GCS_CREDENTIALS_JSON`，或使用 ADC/`GOOGLE_APPLICATION_CREDENTIALS`。
  * `0` none：不存原圖。
* 其他變數：`IMAGE_LOCAL_DIR`（預設 `data/uploads`）、`IMAGE_PUBLIC_BASE_URL`（產生對外 URL 時使用）。
* S3/R2：需 `S3_BUCKET`、`S3_REGION`、`S3_ACCESS_KEY`、`S3_SECRET_KEY`，R2 額外需要 `S3_ENDPOINT_URL`。
* GCS (mode 5)：需 `GCS_BUCKET`；可選 `GCS_CREDENTIALS_JSON`（單行 service account JSON），或使用現有 ADC/`GOOGLE_APPLICATION_CREDENTIALS`。
