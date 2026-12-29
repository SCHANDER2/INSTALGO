# Timeline contract and checks

Run from this skill folder. Python 3.10+ uses only its standard library. Rendering and QC need an existing FFmpeg with the required filters, libx264 and AAC. Set `LB_FFMPEG` to a trusted executable path if needed. No network access is required. Work with trusted local SDR media with square pixels. Validate a timeline's source paths and sizes before processing it.

## Inspect the inputs

`python scripts/inventory.py project/media` reads subdirectories and returns a private JSON index. It groups identical bytes using SHA-256 and identifies unsupported entries, links, empty files and read errors. It ignores Git metadata and skips reparse points. Use fully local folders. Keep redirected output outside the scanned directory and out of version control. Exit 1 means review gaps, 2 means command failure. A supported suffix is no guarantee of decoding. Count the clips actually viewed separately. Keep alternate takes until the creator approves the choice.

## Build the cut

Copy [timeline.json](../assets/timeline.json) into a private project folder. Replace all fictional filenames and values. Paths use forward slashes and stay inside the timeline's directory tree. No URLs, wildcards, sequence patterns, upward traversal or absolute media paths. Use plain filenames. Unknown keys are errors.

| Field | Meaning |
| --- | --- |
| version, width, height, fps | Version 1, even dimensions 64–4096, integer fps 10–60 |
| shots | Ordered, nonempty list. Give each shot a distinct id, file, integer frames and concrete purpose |
| in_s, speed | Source seconds from the start, default 0. Playback multiplier 0.1–8, default 1. Stills always use 0 and 1 |
| mode | `fit` preserves the complete image on black. `fill` crops to cover |
| x, y | For fill only. Fractions of available crop travel, default 0.5. Left/top is 0. Right/bottom is 1. No tracking |
| audio | Optional local files. Each cue has file, frames and optional start_frame, in_s, gain_db, fade_frames. Defaults are zero. Fades cannot overlap. Gain range is −90 to +12 dB |

The source range is `in_s` through `in_s + frames × speed / fps`, exclusive. Output frame numbers start at zero, with `first` included and `stop` excluded. In the example the second shot occupies frames 27 through 71, takes 0.75 s of source and plays for 1.5 s. Still photos have no source end. Retime uses timestamp resampling. Inspect the result for repeated frames.

```sh
python scripts/cut.py plan project/timeline.json
python scripts/cut.py plan project/timeline.json --check-files
python scripts/cut.py render project/timeline.json project/cut-v1.mp4
python scripts/cut.py qc project/cut-v1.mp4
```

Plan validates structure and timing. File checking also verifies existence and nonzero size. Rendering decodes each shot and checks its frame count. A short video fails. Audio cues trim to the requested length, with silence after the available material. Check each audio source for adequate handles. **Source movie audio is always omitted.** To keep authorized dialogue prepare a separate synchronized track. With no audio list the result is silent. All audio tracks mix to stereo 48 kHz AAC with a limiter. Output video is H.264 yuv420p MP4 with fast start. Rendering uses temporary space beside the destination, then checks the result before writing a new output. Existing files are protected.

Supported suffixes are MP4, MOV, MKV, WebM, AVI, M4V, JPEG/JPG, PNG, static WebP, WAV, FLAC, MP3, M4A, AAC and Ogg. Decoder availability varies. There is no transition engine, caption burn-in, stabilization, optical flow, automatic tracking or HDR conversion. Use an appropriate existing editor for those operations.

## Accept or revise

Inspect `flags` even on success. A black interval around 0.15 s, a frozen image around 0.65 s, quiet around 0.6 s or a measured true peak above −1 dBFS can prompt review. These are internal warning thresholds. Intentional stills can trigger freeze detection. Check integrated loudness and peak only when reported. Confirm the audible mix, frame boundaries, orientation, phone crop, first and final frames and caption sync manually. In particular, verify a repeated last frame is intentional. A valid JSON report exits 0. Invalid data or a failed render exits 2.
