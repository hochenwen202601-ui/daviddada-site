# 大衛工控資訊站

整理工業自動化產品資訊的靜態網站，部署於 Vercel：
<https://daviddada.vercel.app/>

## 頁面

| 檔案 | 內容 |
| --- | --- |
| `index.html` | 首頁 |
| `turck.html` | TURCK 圖爾克產品線與 HMI 人機介面 |
| `fuji.html` | 富士電機 MONITOUCH V10 人機介面 |
| `modbus.html` | Modbus TCP 模擬器（需搭配本機橋接器） |
| `style.css` | 全站共用樣式 |

## Modbus TCP 模擬器

瀏覽器無法直接連到區域網路內的 Modbus TCP 裝置，需要先在能連到裝置的
電腦上執行橋接器（只需要 Python 3，不用安裝其他套件）：

```bash
python3 modbus_bridge.py   # Windows 用 python modbus_bridge.py
```

橋接器只監聽本機 `127.0.0.1:8502`，並在伺服器端檢查請求的 Host 與
Origin，只接受白名單內的網站來源。換自訂網域時，記得把新網域的
Origin 加進 `modbus_bridge.py` 的 `ALLOWED_ORIGINS`。

## 本機預覽

```bash
python3 -m http.server 8000
```

然後開啟 <http://localhost:8000/>。

## 部署

推送到 `main` 分支後由 Vercel 自動部署。`robots.txt`、`sitemap.xml`
與搜尋引擎驗證檔請勿刪除。

版權所有 © 2026 DavidDaDa，保留所有權利。
