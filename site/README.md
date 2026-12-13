# 實證地圖網站

- 原始檔：`site/template.html`（版面，與「你的醫生」同風格）、`site/frontier.json`（新藥前線，手動維護並查核）、`site/meta.json`（舊集數的地圖標籤與主題）。
- 產生：在 repo 根目錄執行 `python3 site/build_site.py`，輸出 `evidence/index.html`。
- 網址：https://brain.tox.tw/ 。GitHub Pages 發布的是 gh-pages 分支；`.github/workflows/publish-evidence.yml` 會在 main 的 evidence/index.html 改變時自動複製過去（gh-pages 上的 index.html、privacy.html、terms.html 是 Google OAuth 用的，不要動）。
- 每日失智 Short 與《爭議醫學法庭》排程在 YouTube 上傳成功後會重建並 push。
- 首屏最上方「目前證據最強的方向」三張卡片寫在 `site/meta.json` 的 `top`（手動維護；有新的重大試驗時要更新）。
- 首屏「值得做／別為了防失智去吃」：分組與白話做法寫在 `site/meta.json` 的 `do`、`skip`（ids 對應 episodes 或 entries 的 id）。沒列進分組的新研究會依判決自動加在後面（「別為了防失智去吃」只自動收保健品、藥物與疫苗、抗老療法類，3 星以上）。判決「有幫助」且 ≥4 星者自動標「✓ 證實可預防」。
- 搜尋引擎：`build_site.py` 另外產生每篇研究的單篇網頁 `evidence/s/<id>.html`（有標題、說明、結構化資料）與 `evidence/sitemap.xml`。Google Search Console 的資源請用網址前置字元 `https://brain.tox.tw/`；驗證用的 HTML 檔放在 `site/` 並在 build 時複製到 evidence/。
- 2026-12-09 起正式網址改為 https://brain.tox.tw/ （repo `ck5227/dementia`，每小時與收到通知時從本 repo 的 `evidence/` 同步）。舊網址 `dementia-shorts/evidence/` 仍保留，但 canonical 都指向新網址。
- 2026-12-14 起正式網址為 https://brain.tox.tw/ （ck5227/dementia 的自訂網域；同步改為每 10 分鐘）。
