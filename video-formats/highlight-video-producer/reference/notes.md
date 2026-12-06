# Reference notes — exact ffmpeg recipes

These are the raw commands the toolkit wraps, in case you need to run them by hand.

## Probe
```
ffprobe -v error -select_streams v:0 -show_entries stream=width,height,r_frame_rate,codec_name -of default=noprint_wrappers=1 IN.mp4
fc-list | grep -i "CJK HK"        # Noto Sans CJK HK Bold = .ttc index 4
```

## Cut one labeled segment
```
ffmpeg -y -v error -ss START -t DUR -i IN.mp4 -i label.png \
  -filter_complex "[0:v][1:v]overlay=44:40,format=yuv420p" \
  -r 30 -c:v libx264 -preset veryfast -crf 21 \
  -c:a aac -b:a 160k -ar 44100 -ac 2 -movflags +faststart seg.mp4
```
Use input seeking (`-ss` before `-i`): fast and frame-accurate in modern ffmpeg.

## Concat (segments encoded identically)
```
printf "file '%s'\n" /abs/seg_01.mp4 /abs/seg_02.mp4 ... > concat.txt
ffmpeg -y -v error -f concat -safe 0 -i concat.txt -c copy out.mp4
```

## Burn subtitles (per segment; audio copied = faster)
```
ffmpeg -y -v error -i seg.mp4 -vf "subtitles=subs.ass" \
  -c:v libx264 -preset veryfast -crf 21 -c:a copy -movflags +faststart seg_sub.mp4
```

## ASS style line used (1280x720, PlayRes set in header)
```
Style: Default,Noto Sans CJK HK,46,&H00FFFFFF,&H000000FF,&H4D000000,&H00000000,
       -1,0,0,0,100,100,0,0,3,9,0,2,60,60,46,1
```
- BorderStyle **3** = opaque box; box fill = OutlineColour (`&H4D000000`, dim black).
- Alignment **2** = bottom-centre. MarginV 46 ≈ lower third.
- ScaledBorderAndShadow: yes so the box scales with resolution.

## Label PNG (Pillow)
Charcoal rounded panel + dark-red left accent bar + white HK-bold text, 3× supersample
then LANCZOS downscale for crisp anti-aliasing. See `scripts/highlight.py: render_labels`.

## Throughput
veryfast 720p ≈ 8–10× realtime here. Budget ~5 min of footage per shell call to stay
under the ~45s timeout. Background `nohup` jobs are killed when the call returns — run
synchronously in batches.
