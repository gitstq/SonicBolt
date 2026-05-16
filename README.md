# ⚡ SonicBolt

**Lightning-Fast Cross-Platform Local TTS Engine CLI**
**极速跨平台本地文本转语音引擎命令行工具**

[English](#english) | [简体中文](#简体中文) | [繁體中文](#繁體中文)

---

<a href="https://github.com/gitstq/SonicBolt/releases"><img src="https://img.shields.io/badge/Release-v1.0.0-blue.svg" alt="Release"></a>
<a href="https://github.com/gitstq/SonicBolt/blob/main/LICENSE"><img src="https://img.shields.io/badge/License-MIT-green.svg" alt="License"></a>
<a href="https://www.python.org/downloads/"><img src="https://img.shields.io/badge/Python-3.8+-yellow.svg" alt="Python"></a>
<img src="https://img.shields.io/badge/Cross_Platform-Windows%20%7C%20macOS%20%7C%20Linux-lightgrey.svg" alt="Platform">
<img src="https://img.shields.io/badge/Tests-39%20Passed-brightgreen.svg" alt="Tests">

---

## English

### 🎉 About

**SonicBolt** is a lightweight, lightning-fast, cross-platform Text-to-Speech (TTS) engine that runs **entirely on your local machine**. No internet connection required, no API keys needed, no cloud services — just pure, fast, offline speech synthesis.

Inspired by trending TTS projects like `supertonic`, SonicBolt takes a different approach: instead of relying on platform-specific frameworks (Swift/CoreML), it uses a **pure Python formant synthesis engine** that works everywhere Python runs, with zero heavy dependencies.

### ✨ Core Features

- 🔊 **Pure Python TTS Engine** — No ONNX models, no ML frameworks, just clean Python code
- ⚡ **Lightning Fast** — 25x+ real-time synthesis speed on modern hardware
- 🌍 **Multi-Language Support** — Handles English, Chinese, Japanese, and mixed-language text
- 🎛️ **Full Audio Control** — Adjustable speed (0.25x–4.0x), pitch (0.5x–2.0x), and volume (0.0x–2.0x)
- 📦 **Batch Processing** — Convert multiple text files to audio in parallel
- 🖥️ **Cross-Platform** — Works on Windows, macOS, and Linux
- 📝 **Smart Text Processing** — Automatic sentence segmentation, number expansion, text normalization
- 🎵 **WAV Output** — Standard 16-bit PCM WAV files, universally compatible
- 🧪 **Well Tested** — 39 unit tests with comprehensive coverage
- 📦 **Zero Dependencies** — Only requires Python 3.8+ standard library

### 🚀 Quick Start

**Install:**

```bash
pip install sonicbolt
```

**Or install from source:**

```bash
git clone https://github.com/gitstq/SonicBolt.git
cd SonicBolt
pip install -e .
```

**Basic Usage:**

```bash
# Synthesize text to WAV file
sonicbolt speak -t "Hello World! Welcome to SonicBolt." -o output.wav

# Read text from file
sonicbolt speak -f input.txt -o speech.wav

# Adjust speed, pitch, and volume
sonicbolt speak -t "Fast speech example" -o fast.wav --speed 2.0 --pitch 1.2 --volume 0.8

# Batch process multiple files
sonicbolt batch -f file1.txt file2.txt file3.txt -o ./output/

# Show system information
sonicbolt info

# Run demo
sonicbolt demo
```

### 📖 Advanced Usage

**Python API:**

```python
from sonicbolt.engine import TTSEngine, AudioConfig

# Create engine with custom config
config = AudioConfig(sample_rate=44100, speed=1.5, pitch=1.0, volume=0.9)
engine = TTSEngine(config)

# Synthesize text to WAV file
engine.text_to_wav("Hello! This is SonicBolt.", "output.wav")

# Get raw audio bytes
audio_data = engine.text_to_audio("Custom processing pipeline")

# Estimate duration
duration = engine.get_audio_duration("Your text here")
print(f"Estimated duration: {duration:.1f}s")
```

**Batch Processing:**

```python
from sonicbolt.batch import BatchProcessor
from sonicbolt.engine import AudioConfig

processor = BatchProcessor(AudioConfig(speed=1.5), max_workers=4)

# Discover and process all text files
files = processor.discover_text_files("./texts", recursive=True)
results = processor.process_files(files, "./audio_output")

print(f"Success: {results['success']}, Failed: {results['failed']}")
```

### 💡 Design Philosophy & Roadmap

**Design Principles:**
- **Simplicity First** — Minimal dependencies, maximum compatibility
- **Offline Privacy** — All processing happens locally, no data leaves your machine
- **Extensibility** — Clean architecture designed for future ONNX/ML model integration
- **Developer Friendly** — Comprehensive CLI, Python API, and well-documented code

**Roadmap:**
- [ ] ONNX Runtime backend for production-quality voice models
- [ ] SSML (Speech Synthesis Markup Language) support
- [ ] MP3/OGG output format support
- [ ] Streaming audio output for real-time applications
- [ ] GUI interface for non-technical users
- [ ] Plugin system for custom voice models

### 📦 Build & Deploy

**Install as CLI tool:**

```bash
pip install sonicbolt
```

**Build from source:**

```bash
git clone https://github.com/gitstq/SonicBolt.git
cd SonicBolt
pip install -e .

# Run tests
python -m unittest discover tests -v
```

**Requirements:**
- Python 3.8 or higher
- No additional dependencies required (pure standard library)

### 🤝 Contributing

Contributions are welcome! Please follow these guidelines:

1. 🍴 Fork the repository
2. 🌿 Create a feature branch (`git checkout -b feature/amazing-feature`)
3. 💾 Commit your changes (`git commit -m 'feat: add amazing feature'`)
4. 📤 Push to the branch (`git push origin feature/amazing-feature`)
5. 🎉 Open a Pull Request

**Commit Convention:** Follow [Conventional Commits](https://www.conventionalcommits.org/) format:
- `feat:` New features
- `fix:` Bug fixes
- `docs:` Documentation updates
- `refactor:` Code refactoring
- `test:` Test additions/modifications

### 📄 License

This project is licensed under the MIT License — see the [LICENSE](LICENSE) file for details.

---

## 简体中文

### 🎉 项目介绍

**SonicBolt** 是一款轻量级、极速的跨平台文本转语音（TTS）引擎，**完全在本地运行**。无需联网、无需API密钥、无需云服务——纯本地、快速、离线的语音合成方案。

灵感来源于 GitHub Trending 上的热门 TTS 项目（如 `supertonic`），SonicBolt 采用了不同的技术路线：不依赖平台特定框架（Swift/CoreML），而是使用**纯 Python 共振峰合成引擎**，在任何 Python 可运行的环境都能工作，零重型依赖。

### ✨ 核心特性

- 🔊 **纯 Python TTS 引擎** — 无需 ONNX 模型、无需 ML 框架，纯 Python 实现
- ⚡ **极速合成** — 现代硬件上可达 25x+ 实时合成速度
- 🌍 **多语言支持** — 支持英文、中文、日文及混合语言文本
- 🎛️ **完整音频控制** — 可调节语速（0.25x–4.0x）、音调（0.5x–2.0x）、音量（0.0x–2.0x）
- 📦 **批量处理** — 并行转换多个文本文件为音频
- 🖥️ **跨平台兼容** — 支持 Windows、macOS、Linux
- 📝 **智能文本处理** — 自动分句、数字展开、文本规范化
- 🎵 **WAV 输出** — 标准 16-bit PCM WAV 格式，通用兼容
- 🧪 **完善测试** — 39 个单元测试，全面覆盖
- 📦 **零依赖** — 仅需 Python 3.8+ 标准库

### 🚀 快速开始

**安装：**

```bash
pip install sonicbolt
```

**或从源码安装：**

```bash
git clone https://github.com/gitstq/SonicBolt.git
cd SonicBolt
pip install -e .
```

**基本用法：**

```bash
# 将文本合成为 WAV 文件
sonicbolt speak -t "你好世界！欢迎使用 SonicBolt。" -o output.wav

# 从文件读取文本
sonicbolt speak -f input.txt -o speech.wav

# 调节语速、音调和音量
sonicbolt speak -t "快速语音示例" -o fast.wav --speed 2.0 --pitch 1.2 --volume 0.8

# 批量处理多个文件
sonicbolt batch -f file1.txt file2.txt file3.txt -o ./output/

# 查看系统信息
sonicbolt info

# 运行演示
sonicbolt demo
```

### 📖 详细使用指南

**Python API 调用：**

```python
from sonicbolt.engine import TTSEngine, AudioConfig

# 创建自定义配置的引擎
config = AudioConfig(sample_rate=44100, speed=1.5, pitch=1.0, volume=0.9)
engine = TTSEngine(config)

# 将文本合成为 WAV 文件
engine.text_to_wav("你好！这是 SonicBolt。", "output.wav")

# 获取原始音频字节数据
audio_data = engine.text_to_audio("自定义处理管线")

# 预估音频时长
duration = engine.get_audio_duration("你的文本内容")
print(f"预估时长: {duration:.1f}秒")
```

**批量处理：**

```python
from sonicbolt.batch import BatchProcessor
from sonicbolt.engine import AudioConfig

processor = BatchProcessor(AudioConfig(speed=1.5), max_workers=4)

# 发现并处理所有文本文件
files = processor.discover_text_files("./texts", recursive=True)
results = processor.process_files(files, "./audio_output")

print(f"成功: {results['success']}, 失败: {results['failed']}")
```

### 💡 设计思路与迭代规划

**设计理念：**
- **简洁优先** — 最少依赖，最大兼容性
- **离线隐私** — 所有处理在本地完成，数据不离开你的机器
- **可扩展性** — 清晰的架构设计，为未来 ONNX/ML 模型集成预留接口
- **开发者友好** — 完善的 CLI、Python API 和详细的代码文档

**迭代规划：**
- [ ] ONNX Runtime 后端，支持生产级语音模型
- [ ] SSML（语音合成标记语言）支持
- [ ] MP3/OGG 输出格式支持
- [ ] 流式音频输出，支持实时应用
- [ ] GUI 图形界面，面向非技术用户
- [ ] 插件系统，支持自定义语音模型

### 📦 打包与部署指南

**作为 CLI 工具安装：**

```bash
pip install sonicbolt
```

**从源码构建：**

```bash
git clone https://github.com/gitstq/SonicBolt.git
cd SonicBolt
pip install -e .

# 运行测试
python -m unittest discover tests -v
```

**环境要求：**
- Python 3.8 或更高版本
- 无需额外依赖（纯标准库）

### 🤝 贡献指南

欢迎贡献！请遵循以下指南：

1. 🍴 Fork 本仓库
2. 🌿 创建功能分支 (`git checkout -b feature/amazing-feature`)
3. 💾 提交更改 (`git commit -m 'feat: 新增超棒功能'`)
4. 📤 推送分支 (`git push origin feature/amazing-feature`)
5. 🎉 发起 Pull Request

**提交规范：** 遵循 [Conventional Commits](https://www.conventionalcommits.org/) 格式：
- `feat:` 新功能
- `fix:` 修复问题
- `docs:` 文档更新
- `refactor:` 代码重构
- `test:` 测试相关

### 📄 开源协议

本项目基于 MIT 开源协议发布 — 详见 [LICENSE](LICENSE) 文件。

---

## 繁體中文

### 🎉 專案介紹

**SonicBolt** 是一款輕量級、極速的跨平台文字轉語音（TTS）引擎，**完全在本地運行**。無需連網、無需 API 金鑰、無需雲端服務——純本地、快速、離線的語音合成方案。

靈感來自 GitHub Trending 上的熱門 TTS 專案（如 `supertonic`），SonicBolt 採用了不同的技術路線：不依賴平台特定框架（Swift/CoreML），而是使用**純 Python 共振峰合成引擎**，在任何 Python 可運行的環境都能工作，零重型依賴。

### ✨ 核心特性

- 🔊 **純 Python TTS 引擎** — 無需 ONNX 模型、無需 ML 框架，純 Python 實現
- ⚡ **極速合成** — 現代硬體上可達 25x+ 即時合成速度
- 🌍 **多語言支援** — 支援英文、中文、日文及混合語言文字
- 🎛️ **完整音訊控制** — 可調節語速（0.25x–4.0x）、音調（0.5x–2.0x）、音量（0.0x–2.0x）
- 📦 **批次處理** — 平行轉換多個文字檔案為音訊
- 🖥️ **跨平台相容** — 支援 Windows、macOS、Linux
- 📝 **智慧文字處理** — 自動分句、數字展開、文字規範化
- 🎵 **WAV 輸出** — 標準 16-bit PCM WAV 格式，通用相容
- 🧪 **完善測試** — 39 個單元測試，全面覆蓋
- 📦 **零依賴** — 僅需 Python 3.8+ 標準庫

### 🚀 快速開始

**安裝：**

```bash
pip install sonicbolt
```

**或從原始碼安裝：**

```bash
git clone https://github.com/gitstq/SonicBolt.git
cd SonicBolt
pip install -e .
```

**基本用法：**

```bash
# 將文字合成為 WAV 檔案
sonicbolt speak -t "你好世界！歡迎使用 SonicBolt。" -o output.wav

# 從檔案讀取文字
sonicbolt speak -f input.txt -o speech.wav

# 調節語速、音調和音量
sonicbolt speak -t "快速語音範例" -o fast.wav --speed 2.0 --pitch 1.2 --volume 0.8

# 批次處理多個檔案
sonicbolt batch -f file1.txt file2.txt file3.txt -o ./output/

# 查看系統資訊
sonicbolt info

# 執行演示
sonicbolt demo
```

### 📖 詳細使用指南

**Python API 呼叫：**

```python
from sonicbolt.engine import TTSEngine, AudioConfig

# 建立自訂配置的引擎
config = AudioConfig(sample_rate=44100, speed=1.5, pitch=1.0, volume=0.9)
engine = TTSEngine(config)

# 將文字合成為 WAV 檔案
engine.text_to_wav("你好！這是 SonicBolt。", "output.wav")

# 取得原始音訊位元組資料
audio_data = engine.text_to_audio("自訂處理管線")

# 預估音訊時長
duration = engine.get_audio_duration("你的文字內容")
print(f"預估時長: {duration:.1f}秒")
```

### 💡 設計思路與迭代規劃

**設計理念：**
- **簡潔優先** — 最少依賴，最大相容性
- **離線隱私** — 所有處理在本地完成，資料不離開你的機器
- **可擴展性** — 清晰的架構設計，為未來 ONNX/ML 模型整合預留介面
- **開發者友善** — 完善的 CLI、Python API 和詳細的程式碼文件

**迭代規劃：**
- [ ] ONNX Runtime 後端，支援生產級語音模型
- [ ] SSML（語音合成標記語言）支援
- [ ] MP3/OGG 輸出格式支援
- [ ] 串流音訊輸出，支援即時應用
- [ ] GUI 圖形介面，面向非技術使用者
- [ ] 外掛系統，支援自訂語音模型

### 📦 打包與部署指南

**作為 CLI 工具安裝：**

```bash
pip install sonicbolt
```

**從原始碼建構：**

```bash
git clone https://github.com/gitstq/SonicBolt.git
cd SonicBolt
pip install -e .

# 執行測試
python -m unittest discover tests -v
```

**環境要求：**
- Python 3.8 或更高版本
- 無需額外依賴（純標準庫）

### 🤝 貢獻指南

歡迎貢獻！請遵循以下指南：

1. 🍴 Fork 此儲存庫
2. 🌿 建立功能分支 (`git checkout -b feature/amazing-feature`)
3. 💾 提交變更 (`git commit -m 'feat: 新增超棒功能'`)
4. 📤 推送分支 (`git push origin feature/amazing-feature`)
5. 🎉 發起 Pull Request

**提交規範：** 遵循 [Conventional Commits](https://www.conventionalcommits.org/) 格式：
- `feat:` 新功能
- `fix:` 修復問題
- `docs:` 文件更新
- `refactor:` 程式碼重構
- `test:` 測試相關

### 📄 開源協議

本專案基於 MIT 開源協議發布 — 詳見 [LICENSE](LICENSE) 檔案。

---

<p align="center">
  Built with ⚡ by <a href="https://github.com/gitstq">gitstq</a>
</p>
