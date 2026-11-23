"""清洗：去空格、统一大小写、去重、补空值、统一日期格式。

输入 data/food_inspection_raw.csv -> 输出 data/food_inspection_clean.csv
"""
import pandas as pd

RAW = "data/food_inspection_raw.csv"
OUT = "data/food_inspection_clean.csv"

ITEM_MAP = {
    "农药残留": "农药残留", "兽药残留": "兽药残留", "重金属": "重金属",
    "微生物": "微生物", "添加剂": "添加剂", "过氧化值": "过氧化值",
}

df = pd.read_csv(RAW, encoding="utf-8-sig")
before = len(df)

# 1) 去首尾空格
for col in ["category", "test_item", "unit", "result"]:
    df[col] = df[col].astype(str).str.strip()

# 2) 检测项目统一大小写/中英文映射
df["test_item"] = df["test_item"].str.upper().map(lambda x: ITEM_MAP.get(x.title(), x.title()))

# 3) 单位缺失 -> 标记为"未知单位"，不直接删（保留样本量）
df["unit"] = df["unit"].replace({"": "未知单位", "nan": "未知单位"}).fillna("未知单位")

# 4) 日期统一为 YYYY-MM-DD，并抽出年月
df["test_date"] = pd.to_datetime(df["test_date"], errors="coerce")
df = df.dropna(subset=["test_date"])

# 5) 去重（同一样品编号 + 检测项目视为一条）
df = df.drop_duplicates(subset=["sample_id", "test_item"], keep="first")

# 6) 排序
df = df.sort_values(["test_date", "sample_id"]).reset_index(drop=True)
df["test_date"] = df["test_date"].dt.strftime("%Y-%m-%d")
df["month"] = df["test_date"].str[:7]

df.to_csv(OUT, index=False, encoding="utf-8-sig")
print(f"raw {before} 行 -> clean {len(df)} 行（去重 {before - len(df)} 行）")
