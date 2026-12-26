# CAIScore Desktop & Web App

**v1.1.0** · 肝细胞癌预后与潜在免疫逃逸评分分层 · For research use only

[在线预测 / Web app](https://caiscore.crq.de5.net/) · [正式下载 / Latest release](https://github.com/Reachuchan/CAIScore-Desktop-App/releases/latest)

| 版本 / Edition | 使用方式 / How to run |
| --- | --- |
| [Windows x64](https://github.com/Reachuchan/CAIScore-Desktop-App/releases/download/v1.1.0/CAIScore-v1.1.0-windows-x64.zip) | 完整解压到新目录，运行 CAIScore.exe。包含 R 环境。Extract the whole archive into a fresh folder and run CAIScore.exe. R is included. |
| [macOS 源码版 / Source edition](https://github.com/Reachuchan/CAIScore-Desktop-App/releases/download/v1.1.0/CAIScore-v1.1.0-macOS.zip) | 需自备 Python、Tk、R 和所需 R 包。解压后在终端运行 `bash Start_CAIScore_Mac.command`。Requires a compatible local environment. See below. |
| [网页版 / Web app](https://caiscore.crq.de5.net/) | 浏览器使用，每次提交一个样本。One sample at a time. |

### 更新说明

1.1.0 使用按实际年龄（岁）重新拟合的 Cox 模型，统一列线图总分和 1 至 5 年总体生存概率的计算。使用过旧版的研究者应重新计算分析结果，并记录软件版本。历史版本保留供追溯。已下载的旧版不会自动升级。

### 潜在免疫逃逸评分分层

根据未舍入的 CAIScore 和列线图总分进行探索性分层。列线图总分已包含 CAIScore、实际年龄和 TNM 分期。

| 组别 / Stratum | CAIScore | 列线图总分 / Nomogram total points |
| --- | --- | --- |
| 低 / Low | ≤ 2.3 | ≤ 100 |
| 中 / Medium | > 2.3 | ≤ 100 |
| 中 / Medium | ≤ 2.3 | > 100 |
| 高 / High | > 2.3 | > 100 |

CSV 分层字段为 `Potential_Immune_Escape_Stratum`。该分层不能直接测量免疫逃逸，也未经验证用于判断个体免疫治疗获益或指导用药。

### 输入与核验

桌面端读取制表符分隔的 TXT 或 TSV。第一列为基因符号，后续各列为表达量，每列对应一个样本。样本名须唯一。重复基因的表达量按基因求和。批量输入共用年龄和分期，临床参数不同的样本应分开计算。用户表达矩阵与参考集取基因交集后共同评分，基因覆盖和批次组成可能影响结果。建议使用与研究数据处理方式一致的表达矩阵。桌面端在本机完成计算，网页版将输入提交至服务器。请仅使用有权使用的去标识化数据。

使用内置 test_expression.txt，21 岁，Stage II。预期 CAIScore 约 2.546496，总分 78.57，分层 Medium。1 至 5 年 OS 依次为 90.9%、82.6%、78.6%、74.5%、68.7%。该示例用于功能核验。

### English

Version 1.1.0 uses the refitted Cox model with age in years, the revised nomogram point scale and annual overall survival estimates. Recalculate prior results and report the version used.

**Score-Based Stratification of Potential Immune Escape** uses unrounded CAIScore > 2.3 and nomogram total points > 100. High meets both criteria, Medium meets one, and Low meets neither. The nomogram already includes CAIScore, age and TNM stage. This exploratory classification does not establish immune escape or predict individual treatment benefit.

Desktop input is a tab-separated gene-by-sample matrix. The first column holds gene symbols. All samples in a submission share the same clinical parameters. Scores depend on gene coverage and the combined reference and input matrix. The desktop app runs locally. The web app receives uploaded data. Use de-identified data only.

### Source and macOS

Use Python 3 with Tk, R and the compatible R packages in required_r_packages.txt. The macOS download includes the reference matrix and model parameters. Run `bash Start_CAIScore_Mac.command` from its extracted folder. The launcher checks the bundled sample before starting the interface. This is a source distribution. Native macOS execution has not been verified. The web version is available for users without this environment.

When working from a Git checkout, copy b03.rds and reference_matrix.rds from the macOS source download into caiscore_source/. Verify with `shasum -a 256 -c resources.sha256`. Run `python3 caiscore_desktop_app.py --check-sample` and check for exit code zero. Then start `python3 caiscore_desktop_app.py`. The Windows build uses PyInstaller and CAIScore.spec. The distributed Windows archive includes its own R runtime.

Expected sample output at age 21 and Stage II is 2.546496, 78.57, Medium, with 1–5 year OS of 0.909, 0.826, 0.786, 0.745 and 0.687.
