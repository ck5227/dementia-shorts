# 實證地圖每週更新規則

目的：除了影片之外，網站每週自己更新三件事。讀者和影片相同：台灣 60 歲以上長輩與照顧他們的子女。
**用字、白話、判決、星數（GRADE）規則全部照 `STYLE.md`**；本檔只寫網站專用的部分。

## A. 新藥前線（`site/frontier.json`）
- 查最近 7–14 天阿茲海默症／失智症治療藥的重要消息：第 2、3 期結果、試驗中止、第 3 期啟動、FDA／EMA／台灣食藥署核准或拒絕、已核准藥物（lecanemab、donanemab 等）的新安全性或給付消息。
- 只用原始來源：公司新聞稿、會議摘要、ClinicalTrials.gov、期刊、主管機關公告；新聞只作線索。
- 有變動就更新既有項目或新增項目（同一格式：id、name、target、stage、status = mixed / failed / positive、headline、plain、facts、sources），並更新 `as_of`。項目最多 8 個，過時（超過 12 個月沒消息且不再重要）的移除。
- 嚴守：主要終點沒達標不能寫成成功；次族群、延伸期、非隨機比較要寫清楚。
- `context` 段（已核准藥物）有變動才改。

## B. 文獻速報（`site/entries/brief-<YYYY-MM-DD>-<短名>.json`）
- 每週 2–4 篇，最近 14 天內發表、和失智預防或大腦健康有關、**還沒做成影片**的重要研究。
- 門檻同 STYLE.md 的「夠好的研究」：RCT、系統性回顧／統合分析、或大型前瞻世代研究，發表在有同儕審查的重要期刊，有清楚數字。沒有合格的就少放或不放，不要硬湊。
- `kind: "brief"`。

## C. 經典研究補齊（`site/entries/landmark-<短名>.json`）
- 從 `site/CLASSICS.md` 由上往下，每週 5 篇，做完標記。清單補完後這一段就停止。
- `kind: "landmark"`，date 用製作當天日期。

## entries 檔案格式（每篇一個 JSON）
```json
{
  "id": "landmark-hyvet-cog",                    // 與檔名相同（不含 .json）
  "date": "2026-12-05",
  "kind": "landmark",                          // 或 "brief"
  "topic": "血壓",                              // 血壓、聽力與視力、保健品、抗老療法、生活習慣、運動與睡眠、藥物與疫苗、血糖與體重、大腦與心情、其他
  "chip": "80歲以上降血壓",                      // 地圖短標籤，≤ 8 字
  "title": "80 歲以上的人降血壓，比較不會失智嗎？",  // 白話問句
  "verdict": "還不確定",                         // 有幫助／好像有幫助／還不確定／沒有幫助／可能有害
  "stars": 3,                                   // 1–5，依 STYLE.md GRADE 對照
  "summary": "白話 1–2 句：主要結果與數字（每 100 或 1000 人換算）。",
  "todo": "白話 1 句：你可以做什麼（只建議研究測過的；藥物與保健品要寫先問醫師）。",
  "who": "誰、多少人、哪裡，一句",
  "how": "做了什麼、多久，一句",
  "caveats": ["限制或風險 1", "限制 2"],
  "source": "Lancet Neurol, 2008 · HYVET-COG",
  "doi": "原文的 DOI",                          // 有就填（照原文抄），用來避免和影片重複
  "pro": "給醫療專業人員：設計、樣本數、各組事件數、HR/RR 與 95% CI、GRADE 等級與理由、不良事件、資金來源。"
}
```
- 觀察性研究一律寫「跟…有關」「比較少」，不可寫成因果。
- 每個數字都要能在原文找到；來源網址與原文數字記在同名的 `.sources.md`（放在 `site/entries/`）。
- 全部用自己的話寫，不照抄原文。

## 建置
`python3 site/build_site.py`（會檢查必要欄位；DOI 已出現在影片的會自動略過）。push 到 main 後，`publish-evidence.yml` 會自動同步到 GitHub Pages。
