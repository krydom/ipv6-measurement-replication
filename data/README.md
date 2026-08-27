# data/

三层数据，均**不提交到 Git**，仅保留目录结构。

| 目录 | 内容 | 可变性 |
|---|---|---|
| `raw/` | 测量工具的原始输出 | 只增不改，永不手工编辑 |
| `processed/` | 清洗、解析、聚合后的中间数据 | 可由 `raw/` + 代码完全重建 |
| `external/` | 第三方数据集（IPv6 hitlist、RIR 分配、AS 关系、地理库等） | 只读，记录来源与下载日期 |

## 每次测量的命名与元数据

```
data/raw/2026-08-27_tokyo_alexa-top1m/
├── meta.json
└── <测量输出文件>
```

`meta.json` 建议字段：

```json
{
  "date_start_utc": "2026-08-27T00:00:00Z",
  "date_end_utc":   "2026-08-27T04:12:00Z",
  "vantage_point":  {"location": "Tokyo, JP", "asn": "ASxxxxx", "ipv6": true},
  "target_set":     {"name": "...", "size": 0, "source": "...", "snapshot_date": "..."},
  "tool":           {"name": "...", "version": "...", "args": "..."},
  "notes":          "与原论文条件的差异点"
}
```

`external/` 中每个数据集请附一份 `SOURCE.md`，写明下载 URL、日期、版本与许可。
