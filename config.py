"""
配置文件 - 載入環境變數和常數設定
"""
import os
from dotenv import load_dotenv

# 載入 .env 檔案
load_dotenv()

# Discord 設定
DISCORD_TOKEN = os.getenv('DISCORD_TOKEN')

# Google Sheets 設定
GOOGLE_CREDENTIALS_FILE = os.getenv('GOOGLE_CREDENTIALS_FILE', 'credentials.json')
GOOGLE_CREDENTIALS_JSON = os.getenv('GOOGLE_CREDENTIALS_JSON')  # 雲端部署用（JSON 字串）
SPREADSHEET_ID = os.getenv('SPREADSHEET_ID')
WORKSHEET_NAME = os.getenv('WORKSHEET_NAME', 'Sheet1')

# 分類選項
CATEGORIES = [
    "學習資源與參考",
    "AI 治理",
    "工具分享：OpenAI 生態",
    "工具分享：Google 生態",
    "工具分享：Microsoft 生態",
    "工具分享：RPA 生態",
    "工具分享：其他",
    "市場趨勢/講座分享",
    "專案應用分享",
    "輕分享"
]

# 允許選擇的身分組
ALLOWED_ROLES = [
    "校務",
    "PM",
    "BD",
    "導師",
    "HR",
]

# 開發模式設定（可選）
# 如果設定了 DEBUG_GUILD_IDS，斜線指令會立即同步到指定伺服器
# 留空則使用全球同步（需要等待最多 1 小時）
DEBUG_GUILD_IDS_STR = os.getenv('DEBUG_GUILD_IDS', '')
DEBUG_GUILD_IDS = [int(guild_id.strip()) for guild_id in DEBUG_GUILD_IDS_STR.split(',') if guild_id.strip()]

# 驗證必要設定
def validate_config():
    """驗證必要的環境變數是否已設定"""
    if not DISCORD_TOKEN:
        raise ValueError("請在 .env 檔案中設定 DISCORD_TOKEN")
    if not SPREADSHEET_ID:
        raise ValueError("請在 .env 檔案中設定 SPREADSHEET_ID")
    return True
