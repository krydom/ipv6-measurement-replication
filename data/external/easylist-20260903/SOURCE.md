# SOURCE

- **数据集**：EasyList / EasyPrivacy 过滤规则（广告 / 追踪域名清单）
- **下载 URL**：https://easylist.to/easylist/easylist.txt ， https://easylist.to/easylist/easyprivacy.txt
- **下载日期**：2026-09-03
- **许可**：GPL-3.0 / CC BY-SA 3.0（双许可，学术使用注明来源即可）
- **用途**：VirusTotal 域名分类的**兜底**——VT 对广告竞价/追踪像素主机覆盖不足（top-30 拖累域中 2/3 无标签），
  用 EasyList/EasyPrivacy 的 `||domain^` 规则按主机后缀匹配补标 `ads_tracking`。
  `categorize_deps.py` 输出的 `source` 列区分 vt / easylist / curated，可单独报告 VT-only 口径以对齐原论文。
