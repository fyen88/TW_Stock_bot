import os
from discord.ext import commands
import discord
from dotenv import load_dotenv
from main import get_twse_notice_stocks, get_disposal_stocks

# 從 .env 檔案讀取環境變數
load_dotenv()
TOKEN = os.getenv("DISCORD_TOKEN")

# intents 是要求機器人的權限
intents = discord.Intents.all()

# command_prefix 是前綴符號，可以自由選擇 ($, #, &, !)
bot = commands.Bot(command_prefix="!", intents=intents)

@bot.event
async def on_ready():
    print(f"目前登入身份 --> {bot.user}")

@bot.command()
async def hello(ctx):
    """輸入 !hello 呼叫指令"""
    await ctx.send("Hello, world!")

@bot.command()
async def ping(ctx):
    """檢查機器人延遲"""
    await ctx.send(f"Pong! {round(bot.latency * 1000)}ms")

@bot.command()
async def 注意股(ctx):
    """查詢今日/本週注意股票"""
    try:
        df = get_twse_notice_stocks()
        
        if isinstance(df, str):
            await ctx.send(f"❌ {df}")
            return
        
        if df.empty:
            await ctx.send("📊 今日無公告注意股票資訊")
            return
        
        # 分批傳送（每條訊息 1900 字元以內）
        await ctx.send(f"📊 **公告注意股票** ({len(df)} 筆)")
        
        message = "```\n"
        message += f"{'代號':<8} {'名稱':<12} {'收盤價':>8} {'次數':>4}\n"
        message += "-" * 40 + "\n"
        
        for idx, row in df.iterrows():
            line = f"{str(row['證券代號']):<8} {str(row['證券名稱']):<12} {str(row['收盤價']):>8} {str(row['累計次數']):>4}\n"
            
            # 如果加上這一行會超過限制，先傳送當前訊息再開始新訊息
            if len(message) + len(line) > 1900:
                message += "```"
                await ctx.send(message)
                message = "```\n"
            
            message += line
        
        message += "```"
        await ctx.send(message)
        
    except Exception as e:
        await ctx.send(f"❌ 錯誤: {str(e)}")

@bot.command()
async def 處置股(ctx):
    """查詢處置股票及出關日"""
    try:
        df = get_disposal_stocks()
        
        if isinstance(df, str):
            await ctx.send(f"❌ {df}")
            return
        
        if df.empty:
            await ctx.send("📊 目前無處置股票")
            return
        
        # 分批傳送（每條訊息 1900 字元以內）
        await ctx.send(f"🔴 **處置股票** ({len(df)} 筆)")
        
        message = "```\n"
        message += f"{'代號':<8} {'名稱':<12} {'起迄時間':<18} {'措施':<8}\n"
        message += "-" * 50 + "\n"
        
        for idx, row in df.iterrows():
            stock_no = str(row.get('證券代號', '---'))
            stock_name = str(row.get('證券名稱', '---'))
            period = str(row.get('處置起迄時間', '---'))
            measure = str(row.get('處置措施', '---'))[:8]
            
            line = f"{stock_no:<8} {stock_name:<12} {period:<18} {measure:<8}\n"
            
            # 如果加上這一行會超過限制，先傳送當前訊息再開始新訊息
            if len(message) + len(line) > 1900:
                message += "```"
                await ctx.send(message)
                message = "```\n"
            
            message += line
        
        message += "```"
        await ctx.send(message)
        
    except Exception as e:
        await ctx.send(f"❌ 錯誤: {str(e)}")

if TOKEN:
    bot.run(TOKEN)
else:
    print("錯誤：未找到 DISCORD_TOKEN 環境變數")
    print("請設定環境變數：export DISCORD_TOKEN='your_token_here'")
