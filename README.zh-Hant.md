# Black Background Figures

[English](readme.md) · [中文（简体）](README.zh-Hans.md) · **中文（繁體）**

**讓科學圖表適合黑底投影片，保留資料和有意義的配色。**

這個 skill 源於一個實際需求：照顧面對大面積亮白畫面會感到不適的聽眾。它將科學圖表調整為黑底，同時保留有意義的顏色、文字和資料，讓演講者能根據聽眾的需要調整展示方式，不遺失科學資訊。

它會選擇合適的方法，執行顏色處理程式，再檢查結果。**不會用 AI 重新畫一遍科學圖。**

![這個 skill 如何處理圖表：選擇方法、調整呈現、檢查結果](examples/workflow.zh-Hant.svg)

## 看看效果

以下是四組實際範例，點擊圖片可以放大。複雜圖片需要檢查並設定處理區域，並非所有圖片都能一鍵轉換。

### 彩色示意圖

保留彩色符號和內部文字，調整背景與連接線。這組使用原創合成素材。

[![彩色示意圖處理前後比較](examples/showcase/02_schematic_comparison.png)](examples/showcase/02_schematic_comparison.png)

### 真實分子結構

左：原圖。中：整張圖使用同一規則。右：分區處理，並保護標籤。兩種轉換都使用容差 20；右圖保留了原本的白色標籤文字，仍有少量細邊。

[![分子結構原圖、全域處理與分區處理比較](examples/showcase/03_structures_comparison.png)](examples/showcase/03_structures_comparison.png)

來源：Yoon 等，*Science*（2026），圖 1F，[doi:10.1126/science.aei3472](https://doi.org/10.1126/science.aei3472)。這是第三方論文圖片的局部，原有權利仍適用。

### 用自己的資料繪圖

如果有繪圖程式碼，就用相同資料重新產生黑底版本，保留曲線和誤差棒。這組使用合成資料，從原始程式碼重新繪製。

[![相同曲線資料的白底與黑底版本](examples/showcase/01_curves_comparison.png)](examples/showcase/01_curves_comparison.png)

### 保護定量配色的熱圖

調整周圍背景和標籤，熱圖與色條的像素保持不變。這組使用合成資料。

[![保留熱圖與色條像素的黑底調整](examples/showcase/04_heatmap_comparison.png)](examples/showcase/04_heatmap_comparison.png)

[範例方法與限制](examples/showcase/readme.md) · [像素檢查紀錄](examples/showcase/verification.json)

## 讓 AI 助手使用

將本儲存庫複製到助手的 skills 目錄，資料夾命名為 `black-background-figures`，不要包含 `.git`。安裝下方 Python 相依套件，再附上原始圖片並告訴助手：

> 使用 black-background-figures，將這張圖調整成適合黑底投影片的版本。保留分類配色和清楚的標籤，並提供處理前後的比較。

助手會按照 [SKILL.md](SKILL.md) 操作。如果已有好用的黑底版本，就直接保留。少量不影響閱讀的殘邊可以接受，內容清楚比邊緣絕對乾淨更重要。

## 自己執行程式

需要 Python 3.9 以上、NumPy 和 Pillow。處理程式在本機執行，不需要模型或 API key。

```bash
python -m pip install -r requirements.txt
python scripts/pixel_theme.py examples/synthetic_original.png dark.png --kind line-art
python scripts/verify_theme.py dark.json --source examples/synthetic_original.png
```

複雜圖片先建立分區設定，檢查原圖並編輯設定後，再執行轉換：

```bash
python scripts/region_theme.py init original.png regions.json
python scripts/region_theme.py apply original.png dark.png --config regions.json
python scripts/region_theme.py verify dark.json --source original.png
```

初始設定不會改變任何像素，需要先編輯。詳見[分區設定](references/regions.md)和[命令列說明](references/cli.md)。

## 你會得到什麼

處理後的圖片、前後比較圖、標示所選像素的遮罩，以及處理參數紀錄。驗證程式會檢查儲存的圖片是否與這些參數一致。**仍然需要看圖檢查：**顏色轉換即使執行正確，也可能讓細小的化學鍵或文字變得難以辨識。

凝膠、顯微影像等以亮度承載測量資訊的圖片，應保留原始像素和背景。混合圖中的定量色標也需要保護。如果黑底版本遺失了有用細節，就在淺底圖塊上使用原圖。

以下技術文件目前為英文：[檢查與方法揭露](references/verification.md) · [常見問題](references/visual-decisions.md) · [開發紀錄](progress.md)。

版本 **0.3.0**。尚未選定軟體授權條款。第三方圖片保留其原有權利。
