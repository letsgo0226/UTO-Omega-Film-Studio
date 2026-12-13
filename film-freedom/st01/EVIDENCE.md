# ST01 驗證紀錄（2026-12-13）
- [main 基準](https://github.com/letsgo0226/UTO-Omega-Film-Studio/tree/185005e0fa99007fdb4c31dedfd051906c110cad)：`lfp_atgc_tm_2kb.sh` 一行 1,503 bytes，語法及離線執行通過，輸出 387 候選與有限固定點證明資料；不是製片器。基準 commit 查無 Actions 執行。
- [FILM draft #1](https://github.com/letsgo0226/UTO-Omega-Film-Studio/pull/1) `f4fba5c203e714291fcfad57a2354d3f58de592b`：安排 72 幀、640×360、24fps、無聲。已查 [run 46718626022](https://github.com/letsgo0226/UTO-Omega-Film-Studio/actions/runs/46718626022) 已取消、產物清單空。原腳本本機 Blender 4.3.2 有渲出 12 幀，在 100 秒上限停止，未取得原版三秒 MP4。原始核心無改動。
- [CT draft #2](https://github.com/letsgo0226/UTO-Omega-Film-Studio/pull/2) `92b09cc31a6eaa026361def6c8825ad7d554448d`：v0.1/v0.2/v0.3 三個既有本機測試入口均通過；額外試了 v0.2 的 Python 隔離模式，因同目錄匯入被隔離而失敗，照 README 重跑成功。commit 查無 Actions 執行。
- [GM draft #3](https://github.com/letsgo0226/UTO-Omega-Film-Studio/pull/3) `cc6c9deb3a7da6a42ef4294ea50613252182c550`：8 個既有本機測試通過；commit 查無 Actions 執行。

## 新作《替光留一道縫》ST01
新的原創動畫工程樣片，非完整電影。MP4 4,622,624 bytes；24 秒；1920×1080 H.264 平均 24fps / 576 幀、雙聲道 AAC；四句英語合成試配、兩軌 UTF-8 字幕另有 SRT；樣片 SHA-256 `9bd30b248b1f3f68733d58dd94943938cdf16532ce3d363900027e6fce352f12`。
- 在現成運算環境冷跑、全部重用、故意損毀第二鏡頭後重跑；驗證程式先拒絕損毀，重跑僅重建第二鏡頭：三次最終 MP4 SHA-256 相同。
- 解碼全部畫格；四個鏡頭的動作幅度與切換幅度保留在各 JSON。兩軌字幕由 MP4 抽回後逐字與 SRT 比較，四段時間不相交。獨立解碼驗證四處對白區間的音量高於背景、無飽和；這不是自然度或逐字聽寫的驗收。
- 獨立照片樣張審查：光束由眼高轉向石階的變化可辨；飛蛾輪廓和冷暖配色一致。下版優先做眼睛被照時的反應近景，並拉大踏石及水面反光的亮度差。配音為臨時音質，無繁中人聲；未做 4K、完整電影和公開發布素材的權利驗收。
- 只在此版基準做離線試作與本機測試，未觸發新 CI、修改 workflow、發布影片或新增排程。
