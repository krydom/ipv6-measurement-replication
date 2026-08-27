# code/

- `measurement/` — 对外发起测量的代码。任何会向互联网发包的脚本都放这里，
  并在文件头注明速率限制、目标范围与退避策略。
- `analysis/` — 只读 `data/`、写 `results/` 与 `figures/` 的分析代码。
- `common/` — 双方共用的工具：配置加载、地址与前缀处理、AS 映射、日志。

原则：`measurement/` 与 `analysis/` 单向依赖 `common/`，彼此不互相 import。
