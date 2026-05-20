"""
Discord 資訊分享機器人 - 主程式
使用 Cogs 架構組織程式碼
"""
import asyncio
import discord
import config

# 初始化 Bot（Pycord 使用 discord.Bot）
intents = discord.Intents.default()
intents.message_content = True

bot = discord.Bot(
    intents=intents
)


def load_cogs():
    """載入所有 Cogs (在 bot 啟動前執行)"""
    cogs_to_load = [
        'cogs.share',  # 分享功能 Cog
        'cogs.help',   # 幫助功能 Cog
    ]

    for cog in cogs_to_load:
        try:
            bot.load_extension(cog)
            print(f'✅ 已載入 Cog: {cog}')
        except Exception as e:
            print(f'❌ 載入 Cog 失敗 ({cog}): {e}')


@bot.event
async def on_ready():
    """當機器人準備就緒時執行"""
    print(f'✅ {bot.user} 已成功登入！')
    print(f'機器人 ID: {bot.user.id}')
    print('---')

    # Pycord 自動同步斜線指令，不需要手動 sync
    print(f'✅ 斜線指令已自動同步')

    print('🚀 機器人已準備就緒！')


def main():
    """主程式入口"""
    # 驗證配置
    try:
        config.validate_config()
    except ValueError as e:
        print(f'❌ 配置錯誤: {e}')
        return

    # 載入 Cogs
    load_cogs()

    # 啟動機器人
    try:
        bot.run(config.DISCORD_TOKEN)
    except Exception as e:
        print(f'❌ 機器人啟動失敗: {e}')


if __name__ == '__main__':
    main()
