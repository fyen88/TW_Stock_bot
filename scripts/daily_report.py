"""
GitHub Actions 每日股票報告腳本
每天定時查詢注意股及處置股，發送到 Discord
"""

import os
import sys
from pathlib import Path

# 加入 main.py 所在目錄
sys.path.insert(0, str(Path(__file__).parent.parent))

from main import get_twse_notice_stocks, get_disposal_stocks
import requests

DISCORD_WEBHOOK = os.getenv("DISCORD_WEBHOOK")

def send_to_discord(title: str, content: str):
    """發送訊息到 Discord webhook"""
    if not DISCORD_WEBHOOK:
        print("❌ 未設定 DISCORD_WEBHOOK 環境變數")
        return False
    
    data = {
        "embeds": [
            {
                "title": title,
                "description": content,
                "color": 16711680 if "處置" in title else 255
            }
        ]
    }
    
    try:
        response = requests.post(DISCORD_WEBHOOK, json=data, timeout=10)
        if response.status_code == 204:
            print(f"✅ {title} 已發送到 Discord")
            return True
        else:
            print(f"❌ 發送失敗: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ 錯誤: {e}")
        return False

def format_dataframe_to_text(df, title_type: str) -> str:
    """將 DataFrame 格式化為文字"""
    if df.empty:
        return f"今日無{title_type}資訊"
    
    lines = [f"**{title_type}** ({len(df)} 筆)\n"]
    lines.append("```")
    
    if title_type == "注意股":
        lines.append(f"{'代號':<8} {'名稱':<12} {'收盤價':>8} {'次數':>4}")
        lines.append("-" * 40)
        for _, row in df.iterrows():
            lines.append(f"{str(row['證券代號']):<8} {str(row['證券名稱']):<12} {str(row['收盤價']):>8} {str(row['累計次數']):>4}")
    else:  # 處置股
        lines.append(f"{'代號':<8} {'名稱':<12} {'起迄時間':<18}")
        lines.append("-" * 50)
        for _, row in df.iterrows():
            lines.append(f"{str(row['證券代號']):<8} {str(row['證券名稱']):<12} {str(row.get('處置起迄時間', '---')):<18}")
    
    lines.append("```")
    return "\n".join(lines)

def main():
    """主函數"""
    print("📊 開始查詢股票資訊...")
    
    # 查詢注意股
    print("查詢注意股...")
    df_notice = get_twse_notice_stocks()
    
    if isinstance(df_notice, str):
        print(f"❌ 注意股查詢失敗: {df_notice}")
    else:
        content = format_dataframe_to_text(df_notice, "注意股")
        send_to_discord("📊 每日公告注意股票", content)
    
    # 查詢處置股
    print("查詢處置股...")
    df_disposal = get_disposal_stocks()
    
    if isinstance(df_disposal, str):
        print(f"❌ 處置股查詢失敗: {df_disposal}")
    else:
        content = format_dataframe_to_text(df_disposal, "處置股")
        send_to_discord("🔴 每日處置股票", content)
    
    print("✅ 每日報告完成")

if __name__ == "__main__":
    main()
