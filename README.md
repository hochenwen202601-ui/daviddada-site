# 大衛工控資訊站

整理工業自動化產品資訊的靜態網站，部署於 Vercel：
<https://david.jachyi.com/>（備援：<https://daviddada.vercel.app/>）

## 頁面

| 檔案 | 內容 |
| --- | --- |
| `index.html` | 首頁 |
| `turck.html` | TURCK 圖爾克產品線與 HMI 人機介面 |
| `turck-io-link.html` | IO-Link 知識介紹（TURCK 分支頁） |
| `turck-tben-s2-4iol.html` | TURCK TBEN-S2-4IOL IO-Link 主站模組（TURCK 分支頁） |
| `fuji.html` | 富士電機總覽（HMI 人機界面與 PLC） |
| `fuji-hmi.html` | 富士電機 HMI 人機界面總覽 |
| `fuji-plc.html` | 富士電機 MICREX-SX PLC 總覽（分類與型號頁 fuji-plc-*.html） |
| `fuji-v10.html` | MONITOUCH V10 系列全產品（富士電機分支頁） |
| `fuji-ts.html` | TECHNOSHOT TS 系列全產品（富士電機分支頁） |
| `fuji-ts4000.html` | MONITOUCH TS4000 系列全產品（富士電機分支頁） |
| `fuji-v9.html` | MONITOUCH V9 系列全產品（富士電機分支頁） |
| `style.css` | 全站共用樣式 |

## 本機預覽

```bash
python3 -m http.server 8000
```

然後開啟 <http://localhost:8000/>。

## 部署

推送到 `main` 分支後由 Vercel 自動部署。`robots.txt`、`sitemap.xml`
與搜尋引擎驗證檔請勿刪除。

版權所有 © 2026 DavidDaDa，保留所有權利。

| `fatek.html` | 永宏電機總覽（PLC 三大系列） |
| `fatek-m.html` | 永宏 M 系列 PLC 全產品 |
| `fatek-fbs.html` | 永宏 FBs 系列 PLC 全產品 |
| `fatek-b1.html` | 永宏 B1／B1z／HB1 系列 PLC 全產品 |

- 永宏 HMI：`fatek-p5.html`（P5 HMI 系列）、`fatek-zenit.html`（ZENIT 品牌與方案）

- Pro-face：`proface.html` 總覽，進階／基礎／入門三分類與 13 個系列頁（`proface-*.html`）

Web Analytics 已於 2026-12-20 啟用。
