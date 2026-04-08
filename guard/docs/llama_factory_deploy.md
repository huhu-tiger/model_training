# LlamaFactory 部署与启动指南（Conda + 源码安装）

本文档给出从 `git clone`、创建 Conda 环境、安装依赖，到启动训练/推理/WebUI 的完整流程。

> 适用场景：在本机直接训练 `Qwen/Qwen3.5-0.8B`（推荐源码安装，便于调试与改配置）。

---

## 1. 克隆项目

```bash
git clone --depth 1 https://github.com/hiyouga/LlamaFactory.git
cd LlamaFactory
```

---

## 2. 创建 Conda 环境

> 建议 Python 3.11（与官方 Docker 环境更接近）。

```bash
conda create -n llamafactory python=3.11 -y
conda activate llamafactory
```

可选：升级基础打包工具

```bash
python -m pip install -U pip setuptools wheel
```

---

## 3. 安装 LlamaFactory（源码）

```bash
pip install -e .
pip install -r requirements/metrics.txt
```

如需 DeepSpeed（可选）：

```bash
pip install -r requirements/deepspeed.txt
```

---

## 4. 验证安装

```bash
llamafactory-cli help
```

如果命令可用，说明安装成功。

---

## 5. 启动训练（LoRA 示例）

以仓库内 Qwen3 LoRA 配置为例：

```bash
llamafactory-cli train examples/train_lora/qwen3_lora_sft.yaml
```

> 若训练 `Qwen/Qwen3.5-0.8B`，请复制该 yaml 后修改：
> - `model_name_or_path: Qwen/Qwen3.5-0.8B`
> - `template: qwen3_5`
> - 数据集路径与输出目录按需调整

---

## 6. 启动命令行对话（推理验证）

```bash
llamafactory-cli chat examples/inference/qwen3_lora_sft.yaml
```

---

## 7. 启动 WebUI（图形界面）

```bash
llamafactory-cli webui
```

默认会输出本地访问地址（通常是 `http://127.0.0.1:7860`）。

### 7.1 指定使用某一块 GPU（例如第 5 块）

可通过环境变量 `CUDA_VISIBLE_DEVICES` 限制进程可见显卡。

> 注意：Linux 下 GPU 编号通常从 `0` 开始，因此“第 5 块 GPU”对应编号 `4`。

```bash
CUDA_VISIBLE_DEVICES=5 llamafactory-cli webui
```

如需同时指定端口：

```bash
CUDA_VISIBLE_DEVICES=5 GRADIO_SERVER_PORT=7860 llamafactory-cli webui
```

可先用 `nvidia-smi` 确认机器上的 GPU 编号。

---

## 8. 导出 LoRA 合并模型（可选）

```bash
llamafactory-cli export examples/merge_lora/qwen3_lora_sft.yaml
```

---

## 9. 常见问题

### 9.1 CUDA / 驱动不匹配
- 先执行 `nvidia-smi` 检查驱动
- 再确认 PyTorch CUDA 版本与驱动兼容

### 9.2 显存不足（OOM）
- 降低 `per_device_train_batch_size`
- 开启梯度累积 `gradient_accumulation_steps`
- 使用 LoRA / QLoRA（4bit）
- 适当降低 `cutoff_len`

### 9.3 下载模型慢
- 配置 Hugging Face 镜像或代理
- 提前手动下载模型到本地并使用本地路径

---

## 10. Docker 何时使用

如果你遇到复杂环境冲突（如 CUDA、bitsandbytes、flash-attn 安装问题），再切换 Docker 方案更稳。

快速体验 Docker：

```bash
docker run -it --rm --gpus=all --ipc=host hiyouga/llamafactory:latest
```

但对“频繁改数据与配置”的本地实验，通常源码安装更方便。