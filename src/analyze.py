"""统计与出图：总体不合格率、品类对比、检测项目对比、月度趋势。

输入 data/food_inspection_clean.csv -> 输出 figures/*.png + reports/summary.md
"""
import os
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

# 中文显示：优先用系统里可用的中文字体
for cand in ["Noto Sans CJK SC", "WenQuanYi Zen Hei", "SimHei", "Microsoft YaHei", "Source Han Sans SC"]:
    if any(cand.lower() in f.name.lower() for f in font_manager.fontManager.ttflist):
        plt.rcParams["font.sans-serif"] = [cand]
        break
plt.rcParams["axes.unicode_minus"] = False

CLEAN = "data/food_inspection_clean.csv"
os.makedirs("figures", exist_ok=True)
os.makedirs("reports", exist_ok=True)

df = pd.read_csv(CLEAN, encoding="utf-8-sig")
df["is_fail"] = df["result"].eq("不合格")

total = len(df); fails = int(df["is_fail"].sum())
rate = fails / total if total else 0

# 1) 品类
by_cat = (df.groupby("category")["is_fail"]
            .agg(["count", "sum"])
            .assign(rate=lambda x: x["sum"] / x["count"])
            .sort_values("rate", ascending=False))
by_cat.to_csv("reports/by_category.csv", encoding="utf-8-sig")

fig, ax = plt.subplots(figsize=(8, 4.2), dpi=160)
bars = ax.bar(by_cat.index, by_cat["rate"] * 100, color="#4a7ebb")
ax.set_title(f"各品类不合格率（总体 {rate*100:.2f}%，n={total}）")
ax.set_ylabel("不合格率 / %")
ax.bar_label(bars, fmt="%.2f", padding=2, fontsize=8)
ax.tick_params(axis="x", labelrotation=20)
for s in ("top", "right"): ax.spines[s].set_visible(False)
fig.tight_layout(); fig.savefig("figures/01_by_category.png"); plt.close(fig)

# 2) 检测项目
by_item = (df.groupby("test_item")["is_fail"]
             .agg(["count", "sum"])
             .assign(rate=lambda x: x["sum"] / x["count"])
             .sort_values("rate", ascending=False))
by_item.to_csv("reports/by_item.csv", encoding="utf-8-sig")

fig, ax = plt.subplots(figsize=(8, 4.2), dpi=160)
bars = ax.barh(by_item.index[::-1], by_item["rate"][::-1] * 100, color="#c76b4a")
ax.set_title("各检测项目不合格率")
ax.set_xlabel("不合格率 / %")
ax.bar_label(bars, fmt="%.2f", padding=2, fontsize=8)
for s in ("top", "right"): ax.spines[s].set_visible(False)
fig.tight_layout(); fig.savefig("figures/02_by_item.png"); plt.close(fig)

# 3) 月度趋势
by_month = (df.groupby("month")["is_fail"]
              .agg(["count", "sum"])
              .assign(rate=lambda x: x["sum"] / x["count"]))
by_month.to_csv("reports/by_month.csv", encoding="utf-8-sig")

fig, ax = plt.subplots(figsize=(8, 4), dpi=160)
ax.plot(by_month.index, by_month["rate"] * 100, marker="o", color="#3d8b6d")
ax.set_title("月度不合格率趋势")
ax.set_ylabel("不合格率 / %")
ax.set_xlabel("月份")
ax.grid(alpha=.25)
for s in ("top", "right"): ax.spines[s].set_visible(False)
fig.tight_layout(); fig.savefig("figures/03_by_month.png"); plt.close(fig)

# 4) 高风险组合（品类 × 项目）
cross = (df.groupby(["category", "test_item"])["is_fail"]
           .agg(["count", "sum"])
           .assign(rate=lambda x: x["sum"] / x["count"])
           .query("count >= 30")
           .sort_values("rate", ascending=False))
cross.head(20).to_csv("reports/top_combinations.csv", encoding="utf-8-sig")

top2 = cross.head(2)
lines = [
    "# 分析结论（自动生成）\n",
    f"- 样本总量：**{total}** 条，不合格 **{fails}** 条，总体不合格率 **{rate*100:.2f}%**",
    f"- 不合格率最高的品类：**{by_cat.index[0]}（{by_cat['rate'].iloc[0]*100:.2f}%）**",
    f"- 不合格率最高的检测项目：**{by_item.index[0]}（{by_item['rate'].iloc[0]*100:.2f}%）**",
    "", "## 需要重点关注的两个组合", "",
]
for (c, i), row in top2.iterrows():
    lines.append(f"- **{c} × {i}**：{int(row['count'])} 条样本，不合格率 **{row['rate']*100:.2f}%**")
lines.append("")
lines.append("> 数据为程序生成的合成数据，仅用于演示分析流程，不代表任何真实抽检结果。")
open("reports/summary.md", "w", encoding="utf-8").write("\n".join(lines))
print("\n".join(lines))
