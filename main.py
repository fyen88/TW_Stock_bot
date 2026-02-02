import requests
import pandas as pd
from datetime import date, datetime, timedelta

def get_twse_notice_stocks(target_date: str | None = None):
    """取得證交所注意股票（可以傳入 `target_date` 為 YYYYMMDD 字串，預設為今天；若為週六或週日則改為該週最後一個禮拜五）。"""
    def _effective_date(d: str | None) -> str:
        if d:
            try:
                dt = datetime.strptime(d, "%Y%m%d").date()
            except Exception:
                raise ValueError("target_date 請使用 YYYYMMDD 格式的字串")
        else:
            dt = date.today()

        # Python: Monday=0 ... Sunday=6；若為週六(5)或週日(6)，則回退到當週禮拜五(4)
        wd = dt.weekday()
        if wd >= 5:
            dt = dt - timedelta(days=(wd - 4))

        return dt.strftime("%Y%m%d")
    # 證交所公告注意股票的 API URL
    url = "https://www.twse.com.tw/rwd/zh/announcement/notice"

    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
    }

    eff_date = _effective_date(target_date)
    params = {"response": "json", "startDate": eff_date, "endDate": eff_date}

    response = requests.get(url, headers=headers, params=params)

    print("HTTP status:", response.status_code, "(查詢日期:", eff_date, ")")

    if response.status_code != 200:
        return f"連線失敗，錯誤碼：{response.status_code}"

    try:
        data = response.json()
    except ValueError:
        print("非 JSON 回應:", response.text[:200])
        return pd.DataFrame()

    if 'data' not in data or not data['data']:
        print("回傳 JSON (無資料或格式不同):", data)
        return pd.DataFrame()

    # 使用回傳的欄位名稱動態對應資料，避免 index 不一致的問題
    fields = data.get('fields', [])
    raw_data = data['data']

    results = []
    for item in raw_data:
        row = {fields[i]: item[i] if i < len(item) else None for i in range(len(fields))}
        results.append(row)

    return pd.DataFrame(results)

# 執行測試
df = get_twse_notice_stocks()
print(df.head())

def get_disposal_stocks():
    """取得處置股票資訊（含出關日）"""
    url = "https://www.twse.com.tw/rwd/zh/announcement/punish"
    
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
    }
    
    response = requests.get(url, headers=headers, params={"response": "json"})
    
    print("Disposal HTTP status:", response.status_code)
    
    if response.status_code != 200:
        return f"連線失敗，錯誤碼：{response.status_code}"
    
    try:
        data = response.json()
    except ValueError:
        print("非 JSON 回應:", response.text[:200])
        return pd.DataFrame()
    
    if 'data' not in data or not data['data']:
        print("無處置股資料")
        return pd.DataFrame()
    
    # 使用回傳的欄位名稱動態對應資料
    fields = data.get('fields', [])
    raw_data = data['data']
    
    results = []
    for item in raw_data:
        row = {fields[i]: item[i] if i < len(item) else None for i in range(len(fields))}
        results.append(row)
    
    return pd.DataFrame(results)
    
    response = requests.get(url, headers=headers, params={"response": "json"})
    
    print("Disposal HTTP status:", response.status_code)
    
    if response.status_code != 200:
        return f"連線失敗，錯誤碼：{response.status_code}"
    
    try:
        data = response.json()
    except ValueError:
        print("非 JSON 回應:", response.text[:200])
        return pd.DataFrame()
    
    if 'data' not in data or not data['data']:
        print("無處置股資料")
        return pd.DataFrame()
    
    # 使用回傳的欄位名稱動態對應資料
    fields = data.get('fields', [])
    raw_data = data['data']
    
    results = []
    for item in raw_data:
        row = {fields[i]: item[i] if i < len(item) else None for i in range(len(fields))}
        results.append(row)
    
    return pd.DataFrame(results)