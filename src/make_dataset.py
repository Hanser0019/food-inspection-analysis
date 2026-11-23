"""生成合成抽检数据（非真实数据，仅用于方法演示）。

固定随机种子，任何人 clone 后都能复现同一份数据。
"""
import numpy as np
import pandas as pd
from datetime import date, timedelta

SEED = 20260401
rng = np.random.default_rng(SEED)

CATEGORIES = {
    # 品类: (基线不合格率, 抽样权重)
    "蔬菜":     (0.035, 0.22),
    "水果":     (0.030, 0.18),
    "畜禽肉":   (0.045, 0.16),
    "水产品":   (0.085, 0.14),
    "食用油":   (0.025, 0.10),
    "餐饮食品": (0.050, 0.12),
    "餐饮具":   (0.060, 0.08),
}

ITEMS = {
    "蔬菜":     ["农药残留", "重金属"],
    "水果":     ["农药残留"],
    "畜禽肉":   ["兽药残留", "微生物"],
    "水产品":   ["兽药残留", "重金属"],
    "食用油":   ["过氧化值", "添加剂"],
    "餐饮食品": ["微生物", "添加剂"],
    "餐饮具":   ["微生物"],
}

UNITS = ["第一中学食堂", "城东农贸市场", "惠民超市", "老张饭店", "第三小学食堂",
         "水产批发市场", "王记卤味", "人民路菜市场", "新区幼儿园食堂", "刘氏粮油店"]

START = date(2026, 1, 1)
DAYS = 120
N = 3000

def iso(d):
    return d.isoformat()

rows = []
cats = list(CATEGORIES)
weights = np.array([CATEGORIES[c][1] for c in cats]); weights = weights / weights.sum()

for i in range(1, N + 1):
    cat = rng.choice(cats, p=weights)
    base, _ = CATEGORIES[cat]
    item = rng.choice(ITEMS[cat])
    d = START + timedelta(days=int(rng.integers(0, DAYS)))
    # 夏季（6-8月）微生物类不合格率上浮，制造季节性
    month = d.month
    season = 1.55 if (item == "微生物" and month in (6, 7, 8)) else 1.0
    # 水产品的兽药残留再上浮，让数据里真的存在"高风险组合"
    extra = 1.35 if (cat == "水产品" and item == "兽药残留") else 1.0
    p = min(base * season * extra, 0.35)
    result = "不合格" if rng.random() < p else "合格"
    rows.append({
        "sample_id": f"SP{202600000 + i}",
        "category": cat,
        "test_item": item,
        "unit": rng.choice(UNITS),
        "test_date": iso(d),
        "result": result,
    })

df = pd.DataFrame(rows)
# 故意制造一点脏数据，让清洗环节有活干
dirty_idx = rng.choice(df.index, size=90, replace=False)
df.loc[dirty_idx[:30], "category"] = df.loc[dirty_idx[:30], "category"].str.replace("蔬菜", " 蔬菜 ", regex=False)
df.loc[dirty_idx[30:50], "unit"] = ""
df.loc[dirty_idx[50:70], "test_item"] = df.loc[dirty_idx[50:70], "test_item"].str.upper()
dup = df.sample(40, random_state=SEED)
df = pd.concat([df, dup], ignore_index=True)

out = "data/food_inspection_raw.csv"
df.to_csv(out, index=False, encoding="utf-8-sig")
print(f"wrote {out}: {len(df)} rows, {df['result'].eq('不合格').sum()} 不合格")
