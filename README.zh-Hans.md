# Black Background Figures

[English](readme.md) · **中文（简体）** · [中文（繁體）](README.zh-Hant.md)

**让科学图件适合黑底幻灯片，保留数据和有意义的配色。**

这个 skill 源于一个实际需求：照顾面对大面积亮白画面会感到不适的听众。它将科学图件适配为黑底，同时保留有意义的颜色、文字和数据，让演讲者能根据听众的需要调整展示方式，不丢失科学信息。

它会选择合适的方法，运行颜色处理脚本，再检查结果。**不会用 AI 重新画一遍科学图。**

![这个 skill 如何处理图件：选择方法、调整呈现、检查结果](examples/workflow.zh-Hans.svg)

## 看看效果

下面是四组实际示例，点击图片可以放大。复杂图片需要检查并设置处理区域，并非所有图片都能一键转换。

### 彩色示意图

保留彩色符号和内部文字，调整背景与连接线。这组使用原创合成素材。

[![彩色示意图处理前后对比](examples/showcase/02_schematic_comparison.png)](examples/showcase/02_schematic_comparison.png)

### 真实分子结构

左：原图。中：整张图使用同一规则。右：分区处理，并保护标签。两种转换都使用容差 20；右图保留了原来的白色标签文字，仍有少量细边。

[![分子结构原图、全局处理与分区处理对比](examples/showcase/03_structures_comparison.png)](examples/showcase/03_structures_comparison.png)

来源：Yoon 等，*Science*（2026），图 1F，[doi:10.1126/science.aei3472](https://doi.org/10.1126/science.aei3472)。这是第三方论文图的局部，原有权利仍适用。

### 用自己的数据绘图

如果有绘图代码，就用相同数据重新生成黑底版本，保留曲线和误差棒。这组使用合成数据，从源代码重新绘制。

[![相同曲线数据的白底与黑底版本](examples/showcase/01_curves_comparison.png)](examples/showcase/01_curves_comparison.png)

### 保护定量配色的热图

调整外围背景和标签，热图与色条的像素保持不变。这组使用合成数据。

[![保留热图与色条像素的黑底适配](examples/showcase/04_heatmap_comparison.png)](examples/showcase/04_heatmap_comparison.png)

[示例方法与限制](examples/showcase/readme.md) · [像素检查记录](examples/showcase/verification.json)

## 让 AI 助手使用

将本仓库复制到助手的 skills 目录，文件夹命名为 `black-background-figures`，不要包含 `.git`。安装下方 Python 依赖，再附上原始图片并告诉助手：

> 使用 black-background-figures，把这张图适配到黑底幻灯片。保留分类配色和清楚的标签，并给我处理前后的对比。

助手会按照 [SKILL.md](SKILL.md) 操作。如果已有好用的黑底版本，就直接保留。少量不影响阅读的残边可以接受，内容清楚比边缘绝对干净更重要。

## 自己运行脚本

需要 Python 3.9 及以上、NumPy 和 Pillow。处理脚本在本地运行，不需要模型或 API key。

```bash
python -m pip install -r requirements.txt
python scripts/pixel_theme.py examples/synthetic_original.png dark.png --kind line-art
python scripts/verify_theme.py dark.json --source examples/synthetic_original.png
```

复杂图片先创建分区配置，检查原图并编辑配置后，再执行转换：

```bash
python scripts/region_theme.py init original.png regions.json
python scripts/region_theme.py apply original.png dark.png --config regions.json
python scripts/region_theme.py verify dark.json --source original.png
```

初始配置不会改变任何像素，需要先编辑。详见[分区设置](references/regions.md)和[命令行说明](references/cli.md)。

## 你会得到什么

处理后的图片、前后对比图、标出所选像素的掩码，以及处理参数记录。验证脚本会检查保存的图片是否与这些参数一致。**仍然需要看图检查：**颜色转换即使执行正确，也可能让细小的化学键或文字变得难看清。

凝胶、显微图像等以亮度承载测量信息的图片，应保留原始像素和背景。混合图里的定量色标也需要保护。如果黑底版本丢失了有用细节，就在浅底图块上使用原图。

以下技术文档目前为英文：[检查与方法披露](references/verification.md) · [常见问题](references/visual-decisions.md) · [开发记录](progress.md)。

版本 **0.3.0**。尚未选定软件许可证。第三方图片保留其原有权利。
