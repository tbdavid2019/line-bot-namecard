import os
import sys

# =====================
# 名片資料儲存模式（0: sqlite 預設, 1: firebase）
# =====================
_STORAGE_MODE_MAP = {
    "0": "sqlite",
    "1": "firebase",
    "sqlite": "sqlite",   # 兼容舊值
    "firebase": "firebase"
}
DATA_STORAGE_MODE_RAW = os.getenv("DATA_STORAGE_MODE",
                                  os.getenv("STORAGE_MODE", "0")).lower()
STORAGE_MODE = _STORAGE_MODE_MAP.get(DATA_STORAGE_MODE_RAW)
SQLITE_PATH = os.getenv("SQLITE_PATH", "data/app.db")

# =====================
# 原始圖片儲存模式（0: 不存, 1: 本機資料夾, 2: Firebase Storage (GCS), 3: Cloudflare R2, 4: AWS S3, 5: Google Cloud Storage）
# =====================
_IMAGE_STORAGE_MODE_MAP = {
    "0": "none",
    "1": "local",
    "2": "gcs",
    "3": "r2",
    "4": "s3",
    "5": "gcs_bucket",
    "none": "none",
    "local": "local",
    "gcs": "gcs",
    "r2": "r2",
    "s3": "s3",
    "gcs_bucket": "gcs_bucket",
}
IMAGE_STORAGE_MODE_RAW = os.getenv("IMAGE_STORAGE_MODE", "1").lower()
IMAGE_STORAGE_MODE = _IMAGE_STORAGE_MODE_MAP.get(IMAGE_STORAGE_MODE_RAW)
IMAGE_LOCAL_DIR = os.getenv("IMAGE_LOCAL_DIR", "data/uploads")
IMAGE_PUBLIC_BASE_URL = os.getenv("IMAGE_PUBLIC_BASE_URL", "")

# LIFF / API 分享
LIFF_URL = os.getenv("LIFF_URL", "")
LIFF_API_TOKEN = os.getenv("LIFF_API_TOKEN", "")
CORS_ALLOW_ORIGINS = [
    origin.strip() for origin in os.getenv("CORS_ALLOW_ORIGINS", "*").split(",")
    if origin.strip()
]

# S3 / R2 settings
S3_BUCKET = os.getenv("S3_BUCKET")
S3_REGION = os.getenv("S3_REGION")
S3_ACCESS_KEY = os.getenv("S3_ACCESS_KEY")
S3_SECRET_KEY = os.getenv("S3_SECRET_KEY")
S3_ENDPOINT_URL = os.getenv("S3_ENDPOINT_URL")  # R2 需設定

# GCS bucket (獨立於 Firebase Storage 的自訂 bucket)
GCS_BUCKET = os.getenv("GCS_BUCKET")
GCS_CREDENTIALS_JSON = os.getenv("GCS_CREDENTIALS_JSON")

# =====================
# LINE Bot 設定
# =====================
CHANNEL_SECRET = os.getenv("ChannelSecret", None)
CHANNEL_ACCESS_TOKEN = os.getenv("ChannelAccessToken", None)

# =====================
# LLM 設定
# =====================
LLM_API_KEY = os.getenv("LLM_API_KEY", os.getenv("GEMINI_API_KEY"))
LLM_API_BASE = os.getenv("LLM_API_BASE")  # 可選，預設使用官方端點
LLM_MODEL_TEXT = os.getenv("LLM_MODEL_TEXT", "gemini-2.0-flash")
LLM_MODEL_VISION = os.getenv("LLM_MODEL_VISION", "gemini-2.0-flash")

# =====================
# Firebase 設定
# =====================
FIREBASE_URL = os.environ.get("FIREBASE_URL")
FIREBASE_STORAGE_BUCKET = os.environ.get("FIREBASE_STORAGE_BUCKET")
NAMECARD_PATH = "namecard"

# =====================
# LLM Prompt 設定
# =====================
LLM_IMAGE_PROMPT = os.getenv("LLM_IMAGE_PROMPT", """
這是一張名片，你是一個名片秘書。請將以下資訊整理成 json 給我。
如果看不出來的，幫我填寫 N/A
只好 json 就好:
name, title, address, email, phone, company.
其中 phone 的內容格式為 #886-0123-456-789,1234. 沒有分機就忽略 ,1234
""")

# =====================
# 環境變數檢查
# =====================
if STORAGE_MODE not in ("firebase", "sqlite"):
    print("Storage mode must be 0(sqlite) or 1(firebase).")
    sys.exit(1)
if IMAGE_STORAGE_MODE not in ("none", "local", "gcs", "gcs_bucket", "r2", "s3"):
    print("Image storage mode must be 0(none),1(local),2(firebase storage),5(gcs bucket),3(r2),4(s3).")
    sys.exit(1)
if CHANNEL_SECRET is None:
    print("Specify ChannelSecret as environment variable.")
    sys.exit(1)
if CHANNEL_ACCESS_TOKEN is None:
    print("Specify ChannelAccessToken as environment variable.")
    sys.exit(1)
if LLM_API_KEY is None:
    print("Specify LLM_API_KEY (or GEMINI_API_KEY) as environment variable.")
    sys.exit(1)
if STORAGE_MODE == "firebase" and FIREBASE_URL is None:
    print("Specify FIREBASE_URL as environment variable.")
    sys.exit(1)
