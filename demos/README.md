# Demo recordings

Silent walkthrough videos of the StartWise consultation UI for assignment demonstration and verification.

## Files

| File | Description |
| --- | --- |
| [startwise-demo.mp4](startwise-demo.mp4) | Edited silent demo (~3–3.5 minutes) with visible pointer |
| [startwise-demo-raw.mp4](startwise-demo-raw.mp4) | Raw capture before final encode |

`raw/` and `frames/` (if present locally) are intermediate capture artefacts and are not required to run or grade the project.

## What the demo shows

Typical coverage matches the README try-flows:

1. Unknown bike with electric start and rapid clicking  
2. Yamaha FZ V2 EFI path and explanations  
3. Ray ZR 113 carburettor / cold-start path  
4. Kick-start lever path  

Synthetic answer sequences are for verification only; they are not observations from a physical bike.

## Re-recording (optional)

Recording is **not** required to use the website. The same steps, including Windows command names, are in the root README under **How to run**.

1. Install Playwright for Python and a browser, and ensure `ffmpeg` is on `PATH`. On Windows, if `ffmpeg` is not on `PATH`, the script also searches the user WinGet packages folder, `C:\ffmpeg`, and `C:\Program Files` for `ffmpeg.exe`.
2. Start the app on port 8000 (`python app.py`, or `py -3` / `python3` when `python` is not the 3.10+ command). The recorder always opens `http://127.0.0.1:8000`.
3. Run:

```bash
python scripts/record_demo.py
```

The default browser channel is installed Microsoft Edge (`--channel msedge`). Pass `--channel ""` to use Playwright’s bundled Chromium.

See `scripts/record_demo.py` for flags and output paths. Use `python scripts/map_flows.py` to print consultation sequences used by the recorder.
