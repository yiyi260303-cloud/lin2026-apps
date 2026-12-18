# lin2026

網站：https://yiyi260303-cloud.github.io/lin2026-apps/ 免費小工具（21 個 HTML / PWA App）

免費、免下載、不用註冊。開啟任一 App 後按「安裝到桌面」，即可存成手機桌面捷徑（PWA）。歡迎分享與二創，請保留 lin2026 小標誌與本說明。

## 21 個 App
1. 🧮 [計算機](apps/calculator/) — 買東西、算帳、AA 制都好用，大按鈕不怕按錯。
2. 💰 [記帳本](apps/expense/) — 隨手記支出，自動加總，資料存在手機裡不外傳。
3. ✅ [待辦清單](apps/todo/) — 買菜、繳費、重要事情先記下來，做完打勾。
4. 🍅 [番茄鐘](apps/pomodoro/) — 專心 25 分鐘、休息 5 分鐘，讀書工作都適用。
5. 📏 [單位換算](apps/unit/) — 公分、台斤、坪、華氏溫度，一次換算好。
6. 💱 [匯率換算](apps/currency/) — 出國、網購先換算。連網時抓最新匯率，離線用參考值。
7. ❤️ [BMI 健康計算](apps/bmi/) — 輸入身高體重，快速看健康範圍。
8. 💧 [喝水紀錄](apps/water/) — 每天喝水打卡，目標自己設定。
9. 🔐 [密碼產生器](apps/password/) — 產生好記又安全的密碼，在手機上產生不外傳。
10. 🔳 [QR Code 產生器](apps/qrcode/) — 把網址、文字、電話變成 QR Code，方便分享。
11. 🎲 [抽籤選號](apps/lottery/) — 聚餐抽籤、大樂透與威力彩隨機選號。
12. ⏱️ [碼表倒數](apps/timer/) — 運動、煮東西、讀書計時都方便。
13. 🅿️ [停車位置](apps/parking/) — 記樓層、車位與位置，逛完賣場不迷路。
14. 🏠 [貸款試算](apps/loan/) — 房貸、車貸每月要繳多少，先算清楚。
15. ⛽ [油耗計算](apps/fuel/) — 加油後算油耗與每公里成本。
16. 🧾 [發票小幫手](apps/invoice/) — 記錄發票號碼，開獎時快速找末三碼。
17. 🌙 [農曆日期](apps/lunar/) — 國曆轉農曆，也能算生日、紀念日倒數。
18. 🗣️ [常用英文短句](apps/english/) — 出國、點餐、問路，點一下就唸給你聽。
19. 🆘 [緊急聯絡卡](apps/emergency/) — 把重要資訊存在手機，緊急時一按撥號。
20. 🚛 [垃圾清運提醒](apps/garbage/) — 設定你家的清運星期與時間，不再錯過垃圾車。
21. 🎬 [影片復刻分鏡拆段](apps/storyboard/) — 把喜歡的影片拆成逐段生成提示詞，忠於原著做完整再接起來。

## 發布到 GitHub Pages
1. 在 GitHub 建立公開 repository（建議名稱：`lin2026-apps`）。
2. 把本資料夾全部檔案上傳到 repository 根目錄（`index.html` 要在最上層）。
3. 到 repository 的 **Settings → Pages**，Source 選 **Deploy from a branch**，Branch 選 `main` / `(root)`，按 Save。
4. 等 1–3 分鐘，網址會是 `https://你的帳號.github.io/lin2026-apps/`。
5. 每個 App 的分享連結就是該網址加上 `apps/代號/`，例如 `.../lin2026-apps/apps/expense/`。

> 安裝到桌面（PWA）需要在 HTTPS 網站開啟，GitHub Pages 符合條件。iPhone 請用 Safari 的「分享 → 加入主畫面」；Android Chrome 通常會跳出安裝提示，或從選單選「安裝應用程式」。

## 隱私
記帳、待辦、停車、緊急聯絡卡等資料只存在使用者手機瀏覽器的 localStorage，不會上傳。匯率與 QR Code 功能需要連網查詢外部服務。

## 授權
MIT License，歡迎二創。請保留 lin2026 標誌與授權說明。
