import discord
from discord.ext import commands, tasks
import datetime

TOKEN = "MTQzMzczMDY1NzQyNjczOTI4MQ.GyOgPl.0l1Dncb3QYw3q-nEwrJWE9e2Ur4gsOkXLAHBNQ"
CHANNEL_ID = 829286989617430532  # ← 送信先チャンネルID

intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(command_prefix="!", intents=intents)

# ---- スケジュール設定 ----
# 曜日と時刻を指定（月曜=0, 火曜=1, … 日曜=6）
TARGET_WEEKDAY = 4     # ← 金曜日にしたい場合は4
TARGET_HOUR = 21        # 18時
TARGET_MINUTE = 5      # 30分


# ---- 定期発言ループ ----
@tasks.loop(minutes=1)
async def weekly_message():
    now = datetime.datetime.now()
    # 曜日・時刻が一致したら発言
    if (now.weekday() == TARGET_WEEKDAY and
        now.hour == TARGET_HOUR and
        now.minute == TARGET_MINUTE):
        channel = bot.get_channel(CHANNEL_ID)
        if channel:
            await channel.send("🐾 定期メッセージ：今週もお疲れさまでした！")
        else:
            print("⚠️ チャンネルが見つかりません")


# ---- 起動時処理 ----
@bot.event
async def on_ready():
    print(f"✅ ログイン完了：{bot.user}")
    if not weekly_message.is_running():
        weekly_message.start()


# ---- 次回送信予定を表示 ----
@bot.command()
async def next(ctx):
    now = datetime.datetime.now()
    # 今週の予定日を計算
    days_ahead = (TARGET_WEEKDAY - now.weekday()) % 7
    next_time = now + datetime.timedelta(days=days_ahead)
    next_time = next_time.replace(hour=TARGET_HOUR, minute=TARGET_MINUTE, second=0, microsecond=0)

    # 今日の予定時刻を過ぎていたら翌週に繰り越す
    if next_time <= now:
        next_time += datetime.timedelta(days=7)

    formatted_time = next_time.strftime("%Y-%m-%d (%a) %H:%M")
    await ctx.send(f"📅 次回の定期メッセージは **{formatted_time}** に送信予定です！")

from keep_alive import keep_alive

keep_alive()  # Webサーバー起動（Koyeb/UptimeRobot用）

bot.run(TOKEN)
