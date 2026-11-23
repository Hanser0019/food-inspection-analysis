# 食品抽检数据可视化分析

用 Python 跑通一条完整的数据处理链路：**生成合成数据 → 清洗 → 统计 → 出图 → 结论**。

> ⚠️ 仓库里的数据是 `src/make_dataset.py` 用固定随机种子**生成的合成数据**，不是真实的抽检结果，仅用于演示流程与代码写法。

## 结果

| 指标 | 数值 |
|---|---|
| 样本量 | 3,000 条（原始 3,040，去重 40） |
| 总体不合格率 | **5.30%** |
| 不合格率最高品类 | **水产品 10.05%** |
| 不合格率最高检测项目 | **兽药残留 7.18%** |
| 最需关注的组合 | 水产品 × 重金属 11.44%（201 条） |

![各品类不合格率](figures/01_by_category.png)

![各检测项目不合格率](figures/02_by_item.png)

![月度趋势](figures/03_by_month.png)

## 怎么跑

```bash
pip install -r requirements.txt

python src/make_dataset.py   # 生成合成数据 data/food_inspection_raw.csv
python src/clean.py          # 清洗 -> data/food_inspection_clean.csv
python src/analyze.py        # 出图 -> figures/，结论 -> reports/summary.md
```

## 清洗做了什么

1. 去首尾空格（品类名里混进过空格）
2. 检测项目统一大小写与中文名映射
3. 单位缺失标为「未知单位」，保留样本量而不是直接删除
4. 日期统一为 `YYYY-MM-DD`，并抽出 `month` 字段
5. 按「样品编号 + 检测项目」去重
6. 按日期、样品编号排序

## 目录

```
├── src/
│   ├── make_dataset.py   生成合成数据（固定种子，可复现）
│   ├── clean.py          清洗
│   └── analyze.py        统计与出图
├── data/                 数据（raw / clean）
├── figures/              三张图
├── reports/              分品类、分项目、分月统计 + summary.md
└── requirements.txt
```

## 说明

- 数据字段参考《市场监管总局关于规范食品快速检测使用的意见》（国市监食检规〔2023〕1号）里要求的记录项设计，包括样品名称、被检单位、检测项目、检测日期、检测结果等。
- 代码不依赖任何外部数据源，clone 下来就能跑。
