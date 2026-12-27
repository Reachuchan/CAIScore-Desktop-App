# CAIScore Desktop & Web App

<div align="center">

**CAIScore 临床辅助评估软件 | CAIScore Clinical Prediction App**

[![Online Web App](https://img.shields.io/badge/Online_App-免安装在线版-E65100.svg?logo=googlechrome&logoColor=white)](https://caiscore.crq.de5.net/)
[![Release](https://img.shields.io/badge/Release-v1.1.0-blue.svg)](https://github.com/Reachuchan/CAIScore-Desktop-App/releases/latest)
[![Windows](https://img.shields.io/badge/Windows-x64_Portable-0078D6.svg?logo=windows&logoColor=white)](https://github.com/Reachuchan/CAIScore-Desktop-App/releases/latest)
[![macOS](https://img.shields.io/badge/macOS-Source_Edition-000000.svg?logo=apple&logoColor=white)](https://github.com/Reachuchan/CAIScore-Desktop-App/releases/latest)
![Desktop](https://img.shields.io/badge/Desktop-Local_Computation-success.svg)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

<br/>

**[ 🇨🇳 简体中文 ](#zh-cn)** &nbsp;|&nbsp; **[ 🇺🇸 English ](#en)**

</div>

---

<br/>

<a name="zh-cn"></a>

# 🇨🇳 简体中文

## 🌟 在线免安装网页版（推荐所有用户直接使用）

针对**苹果电脑（Mac）、Windows、iPad 以及手机用户**，我们已部署了免安装的云端计算网页版。

👉 **[点击直接访问 CAIScore 在线网页版（https://caiscore.crq.de5.net/）](https://caiscore.crq.de5.net/)**

> [!TIP]
> **在线版优势**
> - **即开即用**　无需下载离线安装包，浏览器打开即可使用。
> - **跨平台支持**　可通过 Mac、Windows 电脑或移动设备访问。
> - **自动计算**　上传单个样本的表达谱矩阵，输入年龄与 TNM 分期，即可查看 CAIScore、潜在免疫逃逸评分分层、1 至 5 年生存概率及生存曲线。

---

## 🎯 软件简介

**CAIScore** 是一款专为**肝细胞癌 (HCC)** 预后研究设计的综合预测工具。

算法基于多算法集成框架（集成 AUCell、UCell、singscore、ssGSEA 与 Seurat AddModuleScore）计算肿瘤样本的综合基因集特征活性（CAIScore），并结合患者的年龄（Age）与临床 TNM 分期（Stage），通过 Cox 比例风险回归（CPH）列线图（Nomogram）模型，估计 **1 至 5 年的总体生存概率（Overall Survival, OS）**。软件还结合 CAIScore 与列线图总分进行**潜在免疫逃逸评分分层**。

> [!IMPORTANT]
> **v1.1.0** 使用实际年龄（岁）重新拟合 Cox 模型。当前下载包已修复 Windows 中文路径读取问题并简化中英文标题。请用新版重新计算 v1.0.0 的结果。此工具仅供科研，探索性分层不能用于判断个体免疫治疗获益或指导用药。

---

## ⚡ 离线桌面端下载与使用指引

新版界面打开或重置后，年龄、TNM 分期和预测结果均为空。**载入示例** 只填写示例文件、年龄和分期。点击 **开始预测** 并计算成功后，才会显示评分、分层和生存曲线。修改输入后，旧结果会清空。

请从下方链接下载对应平台的压缩包。GitHub 自动生成的 Source code 压缩包对应原始发布标签。

若您需要在无网络的机房或对数据保密有严格要求的环境下使用，可选择本地离线版。

### 🪟 1. Windows 用户（64位绿色便携版）
1. **下载安装包**　👉 **[下载 CAIScore-v1.1.0-windows-x64.zip](https://github.com/Reachuchan/CAIScore-Desktop-App/releases/download/v1.1.0/CAIScore-v1.1.0-windows-x64.zip)** *(约 652 MB)*
2. **解压文件**　下载后完整解压到新目录（例如 `D:\CAIScore\` 或桌面）。
3. **双击启动**　进入文件夹，直接双击 **`CAIScore.exe`** 即可打开主界面（无需额外安装 R 或 Python）。

### 🍎 2. macOS 苹果电脑用户（源码版）
1. **下载源码包**　👉 **[下载 CAIScore-v1.1.0-macOS.zip](https://github.com/Reachuchan/CAIScore-Desktop-App/releases/download/v1.1.0/CAIScore-v1.1.0-macOS.zip)** *(约 81 MB)*
2. **准备运行环境**　完整解压后，请确认已安装 Python 3、Tk、R 及 `required_r_packages.txt` 中列出的依赖包。
3. **启动方式**　在解压目录打开终端，运行 `bash Start_CAIScore_Mac.command`。脚本会先核验示例，再启动软件。此版本尚未在 Mac 真机上验证。

---

## 🔬 核心功能与临床报告输出

| 评估指标 | 临床意义与说明 |
| :--- | :--- |
| **CAIScore** | 综合 5 大算法的归一化基因集活性评分 |
| **Total Points** | 列线图（Nomogram）临床综合评分，整合了 CAIScore、患者年龄与 TNM 分期 |
| **Score-Based Stratification of Potential Immune Escape** | 潜在免疫逃逸评分分层，分为 **低（Low）** / **中（Medium）** / **高（High）** |
| **1~5 年 OS 概率** | 分别预测患者在 1 年、2 年、3 年、4 年、5 年的总生存概率（Overall Survival） |
| **生存概率动态曲线** | 界面直观绘制 1-5 年患者生存趋势曲线图表 |
| **报告一键导出** | 支持一键导出标准 `.csv` 表格报告，便于科研分析与结果留存 |

分层采用未舍入的 CAIScore > 2.3 和列线图总分 > 100 两项标准。两项均满足为高，仅满足一项为中，均未满足为低。

---

## 📊 表达矩阵输入格式规范

桌面端支持制表符分隔的 `.txt` 或 `.tsv` 文件。网页版也支持 `.csv` 和 `.xlsx` 文件，每次提交一个样本。

- **第一行（表头）**　第一列为基因名称标识（如 `Gene`、`Symbol`），后续各列为样本唯一编号（如 `Sample_01`, `GSM362960`）。
- **第一列**　必须为官方标准人类 Gene Symbol（例如 `CD8A`, `GZMB`, `PRF1`, `TP53`）。
- **其余数值列**　对应的基因表达量数值。桌面端批量输入时，各样本共用同一年龄和分期。

### 输入格式示例
```text
Gene	Sample_01	Sample_02	Sample_03
CD8A	12.45	8.32	15.61
GZMB	5.67	2.11	9.84
PRF1	8.90	4.56	11.23
```

> [!NOTE]
> 上例仅展示文件格式。实际计算需与参考矩阵至少有 1,000 个共同基因。桌面端已内置标准测试文件 `test_expression.txt`，点击 **【载入示例】（Load example）** 即可载入。

---

## ❓ 常见问题答疑（FAQ）

<details>
<summary><b>Q1: 优先推荐哪种使用方式？</b></summary>

推荐使用[在线网页版](https://caiscore.crq.de5.net/)，无需下载，浏览器打开即用。网页版会将输入提交至服务器，请仅上传获准使用的去标识化数据。
</details>

<details>
<summary><b>Q2: 离线版数据会泄露吗？</b></summary>

离线版在本机读取表达矩阵并计算结果，无需将数据上传至网站。请妥善保管原始文件及导出的报告。
</details>

---
---

<br/>

<a name="en"></a>

# 🇺🇸 English

## 🌟 Online Web Application (Recommended for All Users)

For **macOS, Windows, iPad, and Mobile users**, a zero-install online cloud edition is live:

👉 **[Click to Access CAIScore Online Web App (https://caiscore.crq.de5.net/)](https://caiscore.crq.de5.net/)**

> [!TIP]
> **Key Highlights of the Web Edition**
> - **Instant Access** — Open the app in a modern browser without downloading the desktop archive.
> - **Cross-Platform Access** — Use a Mac, Windows PC, tablet, or phone.
> - **Prognostic Estimates** — Upload one expression profile and enter age and TNM stage to view CAIScore, score-based stratification of potential immune escape, and 1- to 5-year OS estimates.

---

## 🎯 Overview

**CAIScore** is an ensemble framework for prognostic research in **Hepatocellular Carcinoma (HCC)**.

Integrating five benchmark algorithms (**AUCell**, **UCell**, **singscore**, **ssGSEA**, and **AddModuleScore**), the tool quantifies composite gene signature activity (**CAIScore**). A Cox proportional hazards model combines CAIScore, age in years, and TNM stage to estimate **1- to 5-year overall survival (OS)**. CAIScore and nomogram total points also determine the **score-based stratification of potential immune escape**.

> [!IMPORTANT]
> **v1.1.0** uses a Cox model refitted with age in years. The refreshed download fixes Windows paths containing Chinese characters and simplifies both titles. Recalculate results from v1.0.0. For research use only. The exploratory strata do not establish individual treatment benefit.

---

## ⚡ Offline Desktop Downloads

The app starts and resets with blank age, TNM stage and results. **Load example** fills in the inputs only. Select **Run prediction** to calculate the score, stratum and survival estimates. Changing an input clears previous results.

Use the platform downloads below. GitHub’s automatic Source code archives reflect the original release tag.

For offline environments with strict medical confidentiality requirements:

### 🪟 1. Windows Users (64-bit Portable Edition)
1. **Download Archive**　👉 **[Download CAIScore-v1.1.0-windows-x64.zip](https://github.com/Reachuchan/CAIScore-Desktop-App/releases/download/v1.1.0/CAIScore-v1.1.0-windows-x64.zip)** *(~652 MB)*
2. **Extract**　Unzip to a new folder (e.g. `D:\CAIScore\` or your Desktop).
3. **Launch**　Double-click **`CAIScore.exe`** (no R or Python environment required).

### 🍎 2. macOS Users (Source Edition)
1. **Download Archive**　👉 **[Download CAIScore-v1.1.0-macOS.zip](https://github.com/Reachuchan/CAIScore-Desktop-App/releases/download/v1.1.0/CAIScore-v1.1.0-macOS.zip)** *(~81 MB)*
2. **Extract** the full archive. Install Python 3 with Tk, R, and the packages listed in `required_r_packages.txt`.
3. **Launch** by running `bash Start_CAIScore_Mac.command` from the extracted directory. The launcher checks the sample before opening the interface. This edition has not been tested on Mac hardware.

---

## 🔬 Clinical Output Metrics

| Metric | Clinical Interpretation |
| :--- | :--- |
| **CAIScore** | Scaled composite activity score aggregated across 5 benchmark algorithms |
| **Total Points** | Nomogram score integrating CAIScore, patient Age, and TNM Stage |
| **Score-Based Stratification of Potential Immune Escape** | **Low**, **Medium**, or **High** based on CAIScore and nomogram total points |
| **1- to 5-Year OS** | Predicted Overall Survival probabilities at 1, 2, 3, 4, and 5 years |
| **Survival Trend Curve** | Dynamic survival curve visualization rendered directly in the dashboard |
| **One-Click Export** | Export complete tabular clinical assessment reports in `.csv` format |

The two criteria are unrounded CAIScore > 2.3 and nomogram total points > 100. High meets both, Medium meets one, and Low meets neither.

---

<details>
<summary><b>Input format, sample output and setup from source</b></summary>

Desktop input is a tab-separated gene-by-sample matrix. The first column holds gene symbols. All samples in a submission share the same clinical parameters. Scores depend on gene coverage and the combined reference and input matrix. The desktop app runs locally. The web app receives uploaded data. Use de-identified data only.

When working from a Git checkout, copy b03.rds and reference_matrix.rds from the macOS source download into caiscore_source/. Verify with `shasum -a 256 -c resources.sha256`. Run `python3 caiscore_desktop_app.py --check-sample` and check for exit code zero. Then start `python3 caiscore_desktop_app.py`. The Windows build uses PyInstaller and CAIScore.spec. The distributed Windows archive includes its own R runtime.

Expected sample output at age 21 and Stage II is 2.546496, 78.57, Medium, with 1–5 year OS of 0.909, 0.826, 0.786, 0.745 and 0.687.

</details>

---

## 📄 License

This project is licensed under the [MIT License](LICENSE).
