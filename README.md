# Discord 資訊分享機器人

使用 **[py-cord](https://pycord.dev/)** 與 **Cogs 架構** 建立的 Discord 機器人，提供結構化的資訊分享功能，並自動同步至 Google Sheets。

## 技術棧

- **py-cord** >= 2.7.0（Discord Bot 框架）
- **gspread** >= 6.2.1（Google Sheets API）
- **google-auth** >= 2.41.1（Google 認證）
- **python-dotenv** >= 1.2.1（環境變數管理）

## 如何加入 DC 權限



## 專案架構

```
discord-info-bot/
├── main.py                 # 主程式入口（Bot 初始化與 Cog 載入）
├── config.py               # 配置檔案（環境變數、分類、角色）
├── .env                    # 環境變數設定（不上傳至 Git）
├── requirements.txt        # Python 套件清單
├── cogs/                   # Cogs 模組
│   ├── __init__.py
│   ├── share.py            # 資訊分享功能（Modal 表單 + 角色選擇）
│   └── help.py             # 幫助功能
└── utils/                  # 工具模組
    ├── __init__.py
    └── sheets.py           # Google Sheets 整合
```

## 可用指令

- `/help` — 顯示所有可用指令與已載入模組
- `/infoshare` — 分享資訊到 Google Sheets 並發布至頻道

## UX 流程

### `/infoshare` 指令流程

1. 使用者輸入 `/infoshare`
2. Bot 回覆 ephemeral 訊息（僅使用者可見），顯示分類下拉選單：
   - 學習資源與參考
   - AI 治理
   - 工具分享：OpenAI 生態
   - 工具分享：Google 生態
   - 工具分享：Microsoft 生態
   - 工具分享：RPA 生態
   - 工具分享：其他
   - 市場趨勢/講座分享
   - 專案應用分享
   - 輕分享
3. 使用者選擇分類後，彈出 Modal 表單：
   - 一句話總結（必填）
   - 來源或連結（必填）— 自動偵測並補全網址格式，支援 Markdown 連結
   - Aiworks 點（必填）— 可填「無」
   - 補充（選填）
4. 使用者送出表單後，Bot 顯示角色選擇下拉選單
5. 使用者選擇推薦身分組（可多選，或選擇不標記）：校務、PM、BD、導師、HR
6. Bot 發布格式化 Embed 訊息至頻道，並將資料寫入 [Google Sheets](https://docs.google.com/spreadsheets/d/1U1pdMCJVMUXqcjgE1p3La6Bs7V7AE9a9TTr1kMZbaP8/edit?gid=0#gid=0)

### Google Sheets 欄位

| 時間戳記 | 分類 | 一句話總結 | 來源或連結 | Aiworks 點 | 補充 | 推薦身分組 | 提交者 |
|---------|------|----------|-----------|------------|------|-----------|-------|

## 安裝與設定

### 前置需求

- Python 3.8+
- Discord Bot Token（從 [Discord Developer Portal](https://discord.com/developers/applications) 取得）
- Google Cloud 專案，啟用 Sheets API 並建立 Service Account

### 步驟

1. **建立虛擬環境並安裝套件**

   ```bash
   python3 -m venv myenv
   source myenv/bin/activate  # Windows: myenv\Scripts\activate
   pip install -r requirements.txt
   ```

2. **設定環境變數** — 建立 `.env` 檔案：
    - 之後記得要 ignore，因為我現在只有我知道感覺寫 readme 又不太好所以我先放這邊。

3. **設定 Google Sheets**
   - 將 Service Account JSON 檔案放在專案根目錄
   - 將 Google Sheet 分享給 Service Account 的 email

4. **啟動 Bot**

   ```bash
   python3 main.py
   ```
