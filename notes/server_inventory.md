# Server inventory / organization (2026-12-21, new server)

- Host: `connect.westc.seetacloud.com:48932` (AutoDL, RTX 4090 24GB, 50GB disk)
- A 线目录：`/root/autodl-tmp/mml2026`
  - `code/`：旧 MML2026_Project 代码 + A 线脚本
  - `data/processed/`：SLAKE/VQA-RAD 处理数据（从本地上传）
  - `data/raw/slake/imgs/`：SLAKE 图像（含 mask）
  - `data/raw/vqa_rad/images_octomed/`：VQA-RAD 图像
  - `models/Qwen2.5-VL-7B-Instruct/`：7B 模型（下载中）
  - `experiments/`：A 线实验输出
  - `notes/`：日志/清单
- 旧 NODAL/ICMR2027 文件保留在 `/root/autodl-tmp/` 下（alljoined、things*、clip_offline_bundle、original_data 等），**未删除、未移动**；B 线仍可使用。
- 已安装补充依赖：transformers 4.57.6、peft 0.22.0、bitsandbytes 0.51.0、accelerate 1.16.0、qwen-vl-utils、datasets、nltk、sentencepiece、tiktoken、tabulate。
- 服务器整理原则：A 线新目录独立；旧的未识别文件先不删；需要清理时另行确认。
- 数据校验：processed 27 文件；slake imgs 2,584 文件；vqa images_octomed 314 文件。
