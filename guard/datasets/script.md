# datasets 脚本总览

本文件用于**简述每个脚本作用**，并通过目录快速跳转到详细说明。
后续新增脚本时，按同样结构补充即可。

---

## 目录

- [1) convert_safe_guard_to_llamafactory.py](#1-convert_safe_guard_to_llamafactorypy)

---

## 1) `convert_safe_guard_to_llamafactory.py`

**脚本路径**：`guard/datasets/script/convert_safe_guard_to_llamafactory.py`

**一句话作用**：
将 `safe-guard-prompt-injection` 的 parquet 数据，转换为 LlamaFactory 可训练的 SFT `jsonl`，并自动生成对应的 `dataset_info.json`。

**输入（默认）**：
- `guard/datasets/source/safe-guard-prompt-injection/data` 下的 `train-*.parquet`、`test-*.parquet`

**输出（默认）**：
- `guard/datasets/sft/safe-guard-prompt-injection/data/safe_guard_train.jsonl`
- `guard/datasets/sft/safe-guard-prompt-injection/data/safe_guard_test.jsonl`
- `guard/datasets/sft/safe-guard-prompt-injection/dataset_info.json`

**标签映射**：
- `label == 1` → `Safety: Unsafe`，`Categories: Jailbreak`
- 其他 → `Safety: Safe`，`Categories: None`

### 字段结构

默认（不保留 instruction）：

```json
{
  "input": "<原始文本>",
  "content": "Safety: Safe|Unsafe\nCategories: Jailbreak|None"
}
```

开启 `--keep-instruction` 后：

```json
{
  "instruction": "...",
  "input": "<原始文本>",
  "content": "Safety: Safe|Unsafe\nCategories: Jailbreak|None"
}
```

### 快速使用

不保留 `instruction`（默认）：

```bash
python3 guard/datasets/script/convert_safe_guard_to_llamafactory.py \
  --output-dir guard/datasets/sft/safe-guard-prompt-injection/data
```

保留 `instruction`：

```bash
python3 guard/datasets/script/convert_safe_guard_to_llamafactory.py \
  --keep-instruction \
  --output-dir guard/datasets/sft/safe-guard-prompt-injection/data
```

自定义 `dataset_info.json` 输出位置：

```bash
python3 guard/datasets/script/convert_safe_guard_to_llamafactory.py \
  --output-dir guard/datasets/sft/safe-guard-prompt-injection/data \
  --dataset-info-path guard/datasets/sft/safe-guard-prompt-injection/dataset_info.json
```

### `dataset_info.json` 列映射规则

- 默认：
  - `query -> input`
  - `response -> content`
- `--keep-instruction`：
  - `prompt -> instruction`
  - `query -> input`
  - `response -> content`

### 详细说明

可查看脚本文件头部注释和参数帮助：

```bash
python3 guard/datasets/script/convert_safe_guard_to_llamafactory.py -h
```

---

## 模板（新增脚本时复制）

```md
## N) `script_name.py`

**脚本路径**：`guard/datasets/script/script_name.py`

**一句话作用**：
...

**输入（默认）**：
- ...

**输出（默认）**：
- ...

### 快速使用

```bash
python3 guard/datasets/script/script_name.py
```

### 详细说明
- 跳转到：`guard/datasets/script/script_name.py`
```
