# HAE–Ω ST02
本目錄是原始生成器的衍生建置；不讀歷史影片的像素。`../st01/` 源碼與規格自帶雜湊固定。使用 Python 3.11+、Pillow、現成 FFmpeg（含 flite、ffprobe、x264）與 Noto Serif CJK，單工作者執行：
```sh
timeout 150s python3 build_hae.py --out build-HD
python3 test_math.py
python3 verify_video.py build-HD
timeout 15s python3 build_hae.py --out stills4k --mode stills-4k
timeout 15s python3 build_hae.py --out stills1080 --mode stills-1080
```
成品在 `build-HD/pilot.mp4`。重跑同一輸出目錄可查重用；勿同時在同一目錄啟動多個工作者。所有計算限既有合法環境。藝術比較及數學證明見 REPORT。
