from fastapi import Request, FastAPI, HTTPException, Header, Query
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from linebot.models import MessageEvent, PostbackEvent
from linebot.exceptions import InvalidSignatureError
import firebase_admin
from firebase_admin import credentials
import os
import json

from . import config
from .line_handlers import (
    handle_text_event, handle_image_event, handle_postback_event)
from .bot_instance import close_session, parser

# =====================
# 初始化區塊
# =====================

if config.STORAGE_MODE == "firebase":
    # Firebase 初始化
    firebase_config = {
        "databaseURL": config.FIREBASE_URL,
    }
    # 如果設定了 Storage Bucket，則加入配置
    if config.FIREBASE_STORAGE_BUCKET:
        firebase_config["storageBucket"] = config.FIREBASE_STORAGE_BUCKET

    try:
        cred = credentials.ApplicationDefault()
        firebase_admin.initialize_app(cred, firebase_config)
        print("Firebase Admin SDK initialized successfully.")
    except Exception as e:
        # 若無法從預設檔案載入，改從環境變數解析 JSON
        gac_str = os.environ.get("GOOGLE_APPLICATION_CREDENTIALS_JSON")
        if gac_str:
            cred_json = json.loads(gac_str)
            cred = credentials.Certificate(cred_json)
            firebase_admin.initialize_app(cred, firebase_config)
            print("Firebase Admin SDK initialized successfully from ENV VAR.")
        else:
            print(f"Firebase initialization failed: {e}")
            # 可以選擇在這裡 sys.exit(1) 或讓程式繼續，但 Firebase 功能會失效
else:
    print("STORAGE_MODE=sqlite，略過 Firebase 初始化。")


app = FastAPI()

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=config.CORS_ALLOW_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
if config.IMAGE_STORAGE_MODE == "local":
    # 提供本地圖片靜態路徑
    app.mount(
        "/uploads",
        StaticFiles(directory=config.IMAGE_LOCAL_DIR, check_dir=False),
        name="uploads"
    )


# =====================
# FastAPI 路由 (主入口)
# =====================
@app.post("/")
async def handle_callback(request: Request):
    signature = request.headers["X-Line-Signature"]
    body = (await request.body()).decode()
    try:
        events = parser.parse(body, signature)
    except InvalidSignatureError:
        raise HTTPException(status_code=400, detail="Invalid signature")
    for event in events:
        user_id = event.source.user_id
        if isinstance(event, MessageEvent):
            if event.message.type == "text":
                await handle_text_event(event, user_id)
            elif event.message.type == "image":
                await handle_image_event(event, user_id)
        elif isinstance(event, PostbackEvent):
            await handle_postback_event(event, user_id)
    return "OK"


@app.get("/")
async def health_check():
    return {"status": "ok"}


def _check_liff_token(header_token: str | None, query_token: str | None):
    if config.LIFF_API_TOKEN:
        incoming = header_token or query_token
        if incoming != config.LIFF_API_TOKEN:
            raise HTTPException(status_code=401, detail="Invalid token")


@app.get("/cards/{user_id}/{card_id}")
async def get_card_api(
    user_id: str,
    card_id: str,
    x_liff_api_token: str | None = Header(default=None, convert_underscores=False),
    token: str | None = Query(default=None),
):
    """
    提供 LIFF 讀取單筆名片資料的 API。
    若設定 LIFF_API_TOKEN，需在 Header `X-LIFF-API-TOKEN` 或 query `token` 提供。
    """
    _check_liff_token(x_liff_api_token, token)
    card = firebase_utils.get_card_by_id(user_id, card_id)
    if not card:
        raise HTTPException(status_code=404, detail="card not found")
    # 附帶 card_id / user_id，方便前端使用
    card_with_meta = card.copy()
    card_with_meta["card_id"] = card_id
    card_with_meta["user_id"] = user_id
    return card_with_meta


@app.on_event("shutdown")
async def on_shutdown():
    await close_session()
    print("aiohttp session closed.")
