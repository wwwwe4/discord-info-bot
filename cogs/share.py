"""
Share Cog - 處理資訊分享功能
包含 /share 指令、分類選單、Modal 表單等
"""
import discord
from discord.ext import commands
from discord.ui import Select, View
import re
import config
from utils.sheets import SheetsHandler


class RoleSelectView(discord.ui.View):
    """身分組選擇的 View"""

    def __init__(self, data, sheets_handler, original_interaction):
        super().__init__(timeout=180)  # 3 分鐘超時
        self.data = data
        self.sheets_handler = sheets_handler
        self.original_interaction = original_interaction

        # 建立身分組選單
        role_options = [
            discord.SelectOption(label="不標記身分組", value="none", emoji="❌")
        ]

        # 只添加 config 中指定的身分組
        guild = original_interaction.guild
        if guild and guild.roles:
            for role in guild.roles:
                # 只顯示在 ALLOWED_ROLES 列表中的身分組
                if role.name in config.ALLOWED_ROLES:
                    role_options.append(
                        discord.SelectOption(label=role.name, value=str(role.id))
                    )

        # 創建選單（支援多選，最多可選擇 25 個身分組）
        max_selectable = min(len(role_options), 25)
        select = discord.ui.Select(
            placeholder='選擇哪些身分組應該閱讀此資訊（可多選）',
            options=role_options,
            min_values=1,
            max_values=max_selectable
        )
        select.callback = self.select_callback
        self.add_item(select)

    async def select_callback(self, interaction: discord.Interaction):
        """當使用者選擇身分組時（支援多選）"""
        try:
            selected_values = interaction.data['values']  # 獲取所有選中的值

            # 處理多個推薦身分組
            role_mentions = []
            role_names = []

            # 檢查是否選擇了「不標記身分組」
            if "none" not in selected_values:
                for value in selected_values:
                    role = interaction.guild.get_role(int(value))
                    if role:
                        role_mentions.append(role.mention)
                        role_names.append(role.name)

                # 儲存身分組名稱到資料中（用於 Google Sheets）
                if role_names:
                    self.data['recommended_role'] = ", ".join(role_names)

            # 建立美化的 Embed
            embed = discord.Embed(
                title=f"📚 {self.data['category']}"+ "\n\u200b",
                color=discord.Color.blue(),
                timestamp=discord.utils.utcnow()
            )

            # 添加一句話總結欄位
            embed.add_field(
                name="💬 一句話總結",
                value=self.data['summary'] + "\n\u200b",
                inline=False
            )

            # 添加來源欄位
            # 確保 markdown 連結格式正確（修正不完整的網址）
            source_value = self.data['source']
            # 檢查是否有 markdown 連結格式但缺少 http(s)://
            def fix_markdown_links(text):
                # 匹配 [text](url) 格式，並修正缺少協議的網址
                def add_protocol(match):
                    text_part = match.group(1)
                    url_part = match.group(2)
                    # 如果網址沒有協議，加上 https://
                    if not url_part.startswith(('http://', 'https://')):
                        url_part = 'https://' + url_part
                    return f'[{text_part}]({url_part})'
                return re.sub(r'\[([^\]]+)\]\(([^)]+)\)', add_protocol, text)

            source_value = fix_markdown_links(source_value)

            embed.add_field(
                name="🔗 來源",
                value=source_value + "\n\u200b",
                inline=False
            )

            # 添加 Aiworks 點欄位
            embed.add_field(
                name="💡 Aiworks 點",
                value=self.data['aiworks_points'] + "\n\u200b",
                inline=False
            )

            # 補充（如果有填寫）
            if self.data['note']:
                embed.add_field(
                    name="📝 補充",
                    value=self.data['note'] + "\n\u200b",
                    inline=False
                )

            # 設定頁腳（顯示分享者）
            embed.set_footer(
                text=f"分享者：{self.data['username']}",
                icon_url=self.original_interaction.user.display_avatar.url
            )

            # 準備發送內容
            content = None
            if role_mentions:
                content = " ".join(role_mentions)

            # 回應使用者
            await interaction.response.edit_message(
                content='✅ 分享成功！訊息已發送到頻道。',
                view=None
            )

            # 發送公開訊息到當前頻道
            await self.original_interaction.channel.send(content=content, embed=embed)

            # 儲存到 Google Sheets
            if self.sheets_handler:
                result = self.sheets_handler.append_data(self.data)
                print(f"[DEBUG] 寫入結果: {result}")

        except Exception as e:
            import traceback
            print(f"處理身分組選擇時發生錯誤: {e}")
            print(traceback.format_exc())
            await interaction.response.send_message(
                f'❌ 發生錯誤：{str(e)}',
                ephemeral=True
            )


class ShareModal(discord.ui.DesignerModal):
    """資訊分享的 Modal 表單"""

    def __init__(self, sheets_handler=None):
        super().__init__(title='分享資訊')
        self.sheets_handler = sheets_handler

        # 添加分類選擇 StringSelect (使用 Label 包裝)
        category_label = discord.ui.Label(
            "分類",
            discord.ui.StringSelect(
                placeholder='請選擇分類',
                options=[
                    discord.SelectOption(label=category, value=category)
                    for category in config.CATEGORIES
                ],
                custom_id='category_select'
            ),
            description="請選擇資訊的分類"
        )
        self.add_item(category_label)

        # 一句話總結（必填）
        summary = discord.ui.Label(
            "一句話總結",
            discord.ui.InputText(
                placeholder='請用一句話總結這則資訊',
                required=True,
                max_length=200
            )
        )
        self.add_item(summary)

        # 來源或連結（必填）
        source = discord.ui.Label(
            "來源或連結",
            discord.ui.InputText(
                placeholder='請輸入資訊來源（接受 markdown 格式)',
                required=True,
                style=discord.InputTextStyle.paragraph,
                max_length=500
            )
        )
        self.add_item(source)

        # Aiworks 點（必填）
        aiworks_points = discord.ui.Label(
            "Aiworks 點",
            discord.ui.InputText(
                placeholder='這個資訊跟 Aiworks 的關聯！',
                required=True,
                max_length=50
            )
        )
        self.add_item(aiworks_points)

        # 補充（選填）
        note = discord.ui.Label(
            "補充",
            discord.ui.InputText(
                placeholder='其他補充說明（選填），也可以補充資訊來源',
                required=False,
                style=discord.InputTextStyle.paragraph,
                max_length=1000
            ),
            description="其他補充說明"
        )
        self.add_item(note)

    async def callback(self, interaction: discord.Interaction):
        """當使用者提交表單時的處理 (DesignerModal 使用 callback 而不是 on_submit)"""
        print("=== callback 被調用 ===")
        print(f"Children 數量: {len(self.children)}")
        for i, child in enumerate(self.children):
            print(f"Child {i}: {type(child)} - {child}")
        try:
            # 獲取 Label 包裝的組件值
            # children[0] = category_label (StringSelect)
            # children[1] = summary (InputText)
            # children[2] = source (InputText)
            # children[3] = aiworks_points (InputText)
            # children[4] = note (InputText)

            # 獲取選擇的分類
            category_select = self.children[0].item  # 取得 Label 內的 StringSelect
            category = category_select.values[0] if category_select.values else "未分類"

            # 獲取 InputText 的值
            summary_value = str(self.children[1].item.value)
            source_value = str(self.children[2].item.value)
            aiworks_points_value = str(self.children[3].item.value)
            note_value = str(self.children[4].item.value) if self.children[4].item.value else ''

            # 準備要儲存的資料
            data = {
                'category': category,
                'summary': summary_value,
                'source': source_value,
                'aiworks_points': aiworks_points_value,
                'note': note_value,
                'username': interaction.user.display_name,
                'recommended_role': '不標記身分組'  # 預設值
            }

            # 創建身分組選擇的 View
            role_view = RoleSelectView(data, self.sheets_handler, interaction)

            # 回應使用者，顯示身分組選擇選單
            await interaction.response.send_message(
                '✅ 資訊已準備完成！請選擇哪個身分組應該閱讀此資訊：',
                view=role_view,
                ephemeral=True
            )

        except Exception as e:
            import traceback
            error_details = traceback.format_exc()
            print(f"處理表單提交時發生錯誤: {e}")
            print(f"完整錯誤追蹤:\n{error_details}")

            # 檢查是否已經回應過
            if not interaction.response.is_done():
                await interaction.response.send_message(
                    f'❌ 發生錯誤：{str(e)}',
                    ephemeral=True
                )
            else:
                await interaction.followup.send(
                    f'❌ 發生錯誤：{str(e)}',
                    ephemeral=True
                )


# 舊的 CategorySelect 和 CategoryView 已移除，現在分類選擇直接在 Modal 中

class ShareCog(commands.Cog):
    """分享功能 Cog"""

    def __init__(self, bot: commands.Bot):
        self.bot = bot
        self.sheets_handler = None

        # 初始化 Google Sheets
        print('[DEBUG] ShareCog.__init__() - 正在初始化 Google Sheets...')
        try:
            self.sheets_handler = SheetsHandler()
            # 如果是第一次使用，初始化標題行
            self.sheets_handler.initialize_headers()
            print(f'✅ Google Sheets 已連接')
            print(f'[DEBUG] self.sheets_handler = {self.sheets_handler}')
        except Exception as e:
            print(f'❌ Google Sheets 初始化失敗: {e}')
            print('⚠️ 分享功能將繼續運作，但不會寫入 Google Sheets')
            import traceback
            traceback.print_exc()

    @discord.slash_command(
        name="infoshare",
        description="分享有用的資訊、文章或資源",
        guild_ids=config.DEBUG_GUILD_IDS if config.DEBUG_GUILD_IDS else None
    )
    async def share(self, ctx):
        """
        /infoshare 指令
        直接彈出 Modal 表單，包含分類選擇
        """
        print("=== /infoshare 指令被調用 ===")
        try:
            modal = ShareModal(sheets_handler=self.sheets_handler)
            print(f"Modal 創建成功，children 數量: {len(modal.children)}")
            await ctx.send_modal(modal)
            print("Modal 發送成功")
        except Exception as e:
            import traceback
            print(f"發送 Modal 時出錯: {e}")
            print(traceback.format_exc())

def setup(bot):
    """
    載入 Cog 的 setup 函數
    這是 Pycord Cogs 系統的標準入口
    """
    bot.add_cog(ShareCog(bot))
