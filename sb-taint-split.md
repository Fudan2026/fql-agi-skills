# sb-taint-split

**何时用**：健全性扫描发现部分运行被污染（如参数非有限、数值溢出），要把结果分成「干净子集 / 污染子集」、在干净子集上复算统计、并如实报告污染计数时——R58-CR1 式敏感性复核。
**何时不用**：污染运行该删除（政策是**标 tainted 不删除**，本工具只分离不删）；污染原因未知（先查原因再分离）。
**输入**：① 结果 CSV（含分组列与指标列）；② 健全性扫描 CSV（含同样的分组列 + 污染标记列，如 final_finite）；③ 两组列名映射。
**输出**：污染计数 / 干净计数 + 干净子集的分组统计表；污染行单独列出（标 tainted，不删）。
**失败怎么办**：分组列对不上（join 不中）→ exit 1 并列出未匹配键；扫描文件缺污染列 → exit 2。

## 实现

```bash
python3 scripts/taint_split.py --results <results.csv> --scan <scan.csv> \
    --keys "br,le,seed" [--scan-flag final_finite] [--out clean_stats.csv]
```

- 污染判定：扫描列值为 False/0/否（大小写不敏感）
- 干净子集统计：按分组列（除 keys 外的分组列，如 arm）算 mean/std/n
- 退出码：0 成功（含全干净）；1 存在 join 未匹配键；2 用法/文件缺失

## 纪律

1. **污染运行标 tainted 不删除**——原始 CSV 一行不动，分离只发生在统计层。
2. 干净子集复算的结论要注明「剔除污染后」，不能冒充全量结论。
3. 污染原因要回写 failure 台账（sb-failure-log），本工具只管分离与复算。
