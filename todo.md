TODO - 名片分享與設定優化

- 建立/確認單一 LIFF App：在 LINE Developers 建一個可用 `shareTargetPicker` 的 LIFF，綁同 Channel，記錄 LIFF ID。
- 設計分享 URL 規格：決定參數（如 `?card=<id>` 或短碼），規劃後端查詢名片資料的 API 端點。
- 前端 LIFF 頁面：實作頁面載入參數 → 取名片資料 → 呼叫 `liff.init` → `liff.shareTargetPicker` 或 `liff.sendMessages`，送出同樣的 Flex 卡片。
- 後端 Flex 增加分享按鈕：在回覆的名片 Flex 中加入 URI 按鈕，指向上述 LIFF URL，帶入名片 id/短碼。
- 名片資料查詢 API：提供 LIFF 用的 API（驗證參數、回傳單筆名片資料），必要時加簡易簽名/權限檢查。
- 設定管理：將模型 ID、Channel Token/Secret、Firebase URL/憑證改成環境變數/secret，啟動時檢查必填項。
- 測試：本地/沙箱驗證文本搜尋、圖片上傳、新增名片後的分享流程；檢查分享的 Flex 在手機端顯示正常。 


---
LIFF 要綁同一個 LINE Channel（跟 Bot 同 Channel），但頁面本身可以是獨立的靜態站，不必跟這個 Python 服務同站。重點：

Channel 綁定：在 LINE Developers 為同一個 Channel 建立 LIFF，取得 LIFF ID/URL；LIFF 端才能呼叫 liff.init 與 shareTargetPicker。
靜態託管：可放在任意靜態託管（Cloud Storage + CDN、Vercel、Netlify、GitHub Pages…），網址需加進 LIFF 設定的 URL，並用 https。
後端 API：頁面仍需呼叫本服務的 API 取名片 JSON（例如 /cards/{card_id}），要處理 CORS/驗證（簡易 token 或 HMAC）。
分享流程：LIFF 頁面讀 URL 參數（card_id/短碼）→ fetch 卡片資料 → liff.init(帶 LIFF ID) → liff.shareTargetPicker 或 liff.sendMessages 發送 Flex。
按鈕連結：Flex 卡片中的「分享」按鈕需指向你的 LIFF URL 並帶 card_id；Domain 要在 LIFF 設定允許範圍內。
所以頁面可以與 Python 分開部署，只要同 Channel、API 可存取且 CORS/驗證處理好即可。需要我幫你在後端加 /cards/{card_id} API、CORS、Flex 分享按鈕以及簡單的 LIFF 靜態頁模板嗎？