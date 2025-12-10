TODO - 名片分享與設定優化

- 建立/確認單一 LIFF App：在 LINE Developers 建一個可用 `shareTargetPicker` 的 LIFF，綁同 Channel，記錄 LIFF ID。
- 設計分享 URL 規格：決定參數（如 `?card=<id>` 或短碼），規劃後端查詢名片資料的 API 端點。
- 前端 LIFF 頁面：實作頁面載入參數 → 取名片資料 → 呼叫 `liff.init` → `liff.shareTargetPicker` 或 `liff.sendMessages`，送出同樣的 Flex 卡片。
- 後端 Flex 增加分享按鈕：在回覆的名片 Flex 中加入 URI 按鈕，指向上述 LIFF URL，帶入名片 id/短碼。
- 名片資料查詢 API：提供 LIFF 用的 API（驗證參數、回傳單筆名片資料），必要時加簡易簽名/權限檢查。
- 設定管理：將模型 ID、Channel Token/Secret、Firebase URL/憑證改成環境變數/secret，啟動時檢查必填項。
- 測試：本地/沙箱驗證文本搜尋、圖片上傳、新增名片後的分享流程；檢查分享的 Flex 在手機端顯示正常。 
