# ELH Free Standalone Google Colab Tools｜免費獨立資料與影音工具集

由 **[EasyLifeHub 生活神器研究所](https://easylifehub.net/)** 維護釋出之 10 份獨立免費 Google Colab 實用工具（100% Python 標準函式庫、免註冊帳號、免 API 金鑰、零後端資料回傳）。

10 free, self-contained Google Colab notebooks built strictly with the Python standard library. Run directly in your own Colab runtime with **no account registration, no API keys, and zero data sent to ELH servers**.

## 一鍵開啟工具清單｜Tool Catalog (Click Badge to Run in Colab)

| # | 工具名稱 (繁體中文 / English) | 一鍵開啟 Colab | 原始碼目錄 |
| :---: | :--- | :---: | :---: |
| 1 | **CSV 欄位錯位、未閉合引號與引號內換行檢查工具**<br>_CSV Column, Quote & Multiline Validator_ | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/myappleknight/elh-colab-tools/blob/main/notebooks/csv-validator/notebook.ipynb) | [`notebooks/csv-validator`](https://github.com/myappleknight/elh-colab-tools/tree/main/notebooks/csv-validator) |
| 2 | **Excel／CSV 商品貨號與統一編號前導零遺失檢查工具**<br>_CSV SKU & Business ID Leading-Zero Checker_ | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/myappleknight/elh-colab-tools/blob/main/notebooks/sku-leading-zero/notebook.ipynb) | [`notebooks/sku-leading-zero`](https://github.com/myappleknight/elh-colab-tools/tree/main/notebooks/sku-leading-zero) |
| 3 | **單行商品清單固定分隔符拆分與缺欄檢查教學**<br>_Fixed-Delimiter Product Line Splitter_ | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/myappleknight/elh-colab-tools/blob/main/notebooks/dm-basic-split/notebook.ipynb) | [`notebooks/dm-basic-split`](https://github.com/myappleknight/elh-colab-tools/tree/main/notebooks/dm-basic-split) |
| 4 | **CSV 重複資料列與指定主鍵重複群組檢查工具**<br>_CSV Duplicate Row & Composite Key Inspector_ | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/myappleknight/elh-colab-tools/blob/main/notebooks/duplicate-rows/notebook.ipynb) | [`notebooks/duplicate-rows`](https://github.com/myappleknight/elh-colab-tools/tree/main/notebooks/duplicate-rows) |
| 5 | **SRT 字幕時間碼格式、重疊、逆序與空字幕診斷工具**<br>_SRT Subtitle Timestamp & Overlap Validator_ | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/myappleknight/elh-colab-tools/blob/main/notebooks/srt-timestamp/notebook.ipynb) | [`notebooks/srt-timestamp`](https://github.com/myappleknight/elh-colab-tools/tree/main/notebooks/srt-timestamp) |
| 6 | **繁中字幕單行寬度、中英混排與避頭尾標點預覽工具**<br>_Traditional Chinese Subtitle Line-Length Previewer_ | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/myappleknight/elh-colab-tools/blob/main/notebooks/cjk-subtitle-lines/notebook.ipynb) | [`notebooks/cjk-subtitle-lines`](https://github.com/myappleknight/elh-colab-tools/tree/main/notebooks/cjk-subtitle-lines) |
| 7 | **AI 影片生成點數、片長與抽卡重試成本計算器**<br>_AI Video Generation Credits & Reroll Cost Calculator_ | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/myappleknight/elh-colab-tools/blob/main/notebooks/video-cost/notebook.ipynb) | [`notebooks/video-cost`](https://github.com/myappleknight/elh-colab-tools/tree/main/notebooks/video-cost) |
| 8 | **中英混排旁白腳本字數與口播片長區間估算工具**<br>_Bilingual Voiceover Script Duration Estimator_ | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/myappleknight/elh-colab-tools/blob/main/notebooks/script-duration/notebook.ipynb) | [`notebooks/script-duration`](https://github.com/myappleknight/elh-colab-tools/tree/main/notebooks/script-duration) |
| 9 | **公開資料統計常見陷阱：缺值不補零、有效分母與分組回算教學**<br>_Clean Summary Statistics & Missing-Value Denominator Tutorial_ | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/myappleknight/elh-colab-tools/blob/main/notebooks/embedded-statistics/notebook.ipynb) | [`notebooks/embedded-statistics`](https://github.com/myappleknight/elh-colab-tools/tree/main/notebooks/embedded-statistics) |
| 10 | **CSV 分組金額精確加總與可重讀報表匯出工具**<br>_CSV Group-By Decimal Aggregator & Exporter_ | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/myappleknight/elh-colab-tools/blob/main/notebooks/upload-summary/notebook.ipynb) | [`notebooks/upload-summary`](https://github.com/myappleknight/elh-colab-tools/tree/main/notebooks/upload-summary) |

## 隱私、安全與零成本承諾｜Privacy & Zero-Backend Guarantee
- **純本地／個人 Colab 運算**：所有程式僅使用 Python 標準庫，在您自己的 Google Colab 執行環境內處理檔案。
- **無隱形遙測與憑證**：不含任何外部追蹤請求、私有金鑰或付費 API 呼叫。
- **開源授權**：全儲存庫採用 [MIT License](./LICENSE)。

## 相關官方服務｜Related EasyLifeHub Services
- [EasyLifeHub 生活神器研究所（官網首頁）](https://easylifehub.net/)
- [百貨商品行銷 DM 格式轉換工作台](https://easylifehub.net/dm-format-converter/)
- [Taiwan Company Data API（台灣公司登記結構化英文 JSON API）](https://api.easylifehub.net/tw/)
- [ELH 原創音樂素材庫](https://easylifehub.net/music-library/)
