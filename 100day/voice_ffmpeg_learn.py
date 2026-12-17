import subprocess
from pathlib import Path

def ffmpeg_cut(input_file, output_file, start, duration=None,
               reencode=False, audio_codec="libmp3lame"):
    """
    reencode=True  : 重新编码，切割点精确到毫秒（慢）
    reencode=False : -c copy 流复制，速度快但可能偏移（关键帧对齐）
    """
    cmd = ["ffmpeg", "-y", "-i", input_file, "-ss", str(start)]

    if duration is not None:
        cmd += ["-t", str(duration)]

    if reencode:
        if output_file.endswith(".mp3"):
            cmd += ["-c:a", audio_codec, "-q:a", "2"]
        elif output_file.endswith(".wav"):
            cmd += ["-c:a", "pcm_s16le"]
        else:
            cmd += ["-c:a", "aac", "-b:a", "192k"]
    else:
        cmd += ["-c", "copy"]

    cmd.append(output_file)

    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
    if r.returncode != 0:
        raise RuntimeError(r.stderr)
    return Path(output_file)


# 示例
ffmpeg_cut("output.mp3", "./output/output3.mp3", start="00:08:00", duration="00:15:24", reencode=True)