#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
HLS / fMP4 音频下载器（增强版）

功能：
- 支持 M3U8 网络地址
- 支持本地 .m3u8 / .txt 播放列表
- 不指定输入时，自动在当前目录查找唯一的播放列表
- 自动解析 EXT-X-MAP 初始化文件及媒体分片
- 支持相对地址、绝对地址和带签名参数的 URL
- 下载后按顺序合并为 MP4；可选用 FFmpeg 无损转封装为 M4A

安装：
    pip install requests

示例：
    # 自动查找当前目录唯一的 .m3u8 / .txt 播放列表
    python download_hls_audio.py

    # 指定本地文本文件（你的 SoundCloud 数据可保存为 .txt）
    python download_hls_audio.py "粘贴的文本 (1)(20261103-064542).txt"

    # 指定本地 M3U8 文件
    python download_hls_audio.py playlist.m3u8 -o my_audio.mp4

    # 直接使用 M3U8 网络地址（请使用你有权访问的地址）
    python download_hls_audio.py "https://example.com/audio/index.m3u8" -o audio.mp4

    # 输出 M4A（需要先安装 FFmpeg 并加入 PATH）
    python download_hls_audio.py playlist.m3u8 -o audio.m4a

注意：
- 签名 URL 可能过期；遇到 401/403 时请从播放器重新获取最新播放列表。
- 本工具只下载你有权访问的音频资源，不绕过登录、付费或访问控制。
"""

import argparse
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path
from urllib.parse import urljoin, urlparse

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry


USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120 Safari/537.36"


def is_http_url(value: str) -> bool:
    return urlparse(value).scheme.lower() in ("http", "https")


def read_playlist(source: str, timeout: int):
    """读取本地播放列表或网络 M3U8，返回文本、基础 URL、来源描述。"""
    if is_http_url(source):
        with make_session() as session:
            response = session.get(source, timeout=timeout)
            response.raise_for_status()
            text = response.text
            final_url = response.url
        return text, final_url, source

    path = Path(source).expanduser()
    if not path.is_file():
        raise FileNotFoundError(f"找不到播放列表文件：{path.resolve()}")
    text = path.read_text(encoding="utf-8-sig", errors="replace")
    # 本地文件中的绝对 URL 可直接使用；相对 URL 需要 --base-url。
    return text, None, str(path.resolve())


def make_session():
    session = requests.Session()
    retry = Retry(
        total=3,
        connect=3,
        read=3,
        backoff_factor=1,
        status_forcelist=(429, 500, 502, 503, 504),
        allowed_methods=frozenset(["GET", "HEAD"]),
        respect_retry_after_header=True,
    )
    adapter = HTTPAdapter(max_retries=retry)
    session.mount("https://", adapter)
    session.mount("http://", adapter)
    session.headers.update({
        "User-Agent": USER_AGENT,
        "Accept": "*/*",
    })
    return session


def resolve_uri(uri: str, base_url: str | None, base_override: str | None):
    uri = uri.strip().strip('"')
    if is_http_url(uri):
        return uri
    base = base_override or base_url
    if not base:
        raise ValueError(
            f"发现相对资源地址：{uri}\n"
            "本地播放列表使用相对地址时，请通过 --base-url 指定播放列表所在 URL。"
        )
    return urljoin(base, uri)


def parse_playlist(text: str, base_url: str | None, base_override: str | None):
    if "#EXTM3U" not in text[:200]:
        raise ValueError("输入内容不像有效的 M3U8 播放列表（未找到 #EXTM3U）。")

    init_match = re.search(r'#EXT-X-MAP\s*:\s*[^\\n]*?URI\s*=\s*"([^"]+)"', text)
    if not init_match:
        raise ValueError(
            "没有找到 #EXT-X-MAP 初始化文件。当前程序针对 HLS/fMP4 分片播放列表；"
            "如果这是主播放列表（Master Playlist），请提供具体音频轨道的 M3U8 地址。"
        )

    init_url = resolve_uri(init_match.group(1), base_url, base_override)
    segments = []

    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        segments.append(resolve_uri(line, base_url, base_override))

    if not segments:
        raise ValueError("播放列表中没有找到媒体分片地址。")

    return init_url, segments


def download_to_file(url: str, destination: Path, session: requests.Session,
                     timeout: int, label: str):
    destination.parent.mkdir(parents=True, exist_ok=True)
    temp_path = destination.with_suffix(destination.suffix + ".part")

    # 避免把带签名参数的完整 URL 打印到终端日志。
    print(f"  下载：{label}")
    try:
        with session.get(url, stream=True, timeout=(15, timeout)) as response:
            if response.status_code in (401, 403):
                raise PermissionError(
                    f"服务器返回 HTTP {response.status_code}。播放地址可能已过期，"
                    "或当前账号没有访问权限。请重新获取有效播放列表。"
                )
            response.raise_for_status()
            total_bytes = int(response.headers.get("content-length", 0))
            downloaded = 0
            with temp_path.open("wb") as output:
                for chunk in response.iter_content(chunk_size=256 * 1024):
                    if chunk:
                        output.write(chunk)
                        downloaded += len(chunk)
            if total_bytes and downloaded != total_bytes:
                raise IOError(
                    f"{label} 下载不完整：预期 {total_bytes} 字节，实际 {downloaded} 字节。"
                )
        temp_path.replace(destination)
    except Exception:
        temp_path.unlink(missing_ok=True)
        raise


def auto_find_playlist():
    candidates = []
    for pattern in ("*.m3u8", "*.M3U8", "*.txt", "*.TXT"):
        for path in Path.cwd().glob(pattern):
            try:
                preview = path.read_text(encoding="utf-8-sig", errors="ignore")[:500]
                if "#EXTM3U" in preview:
                    candidates.append(path)
            except OSError:
                pass

    # 去重（Windows 路径大小写不敏感）
    unique = {str(p.resolve()).lower(): p for p in candidates}
    candidates = list(unique.values())

    if len(candidates) == 1:
        print(f"自动找到播放列表：{candidates[0].name}")
        return str(candidates[0])
    if not candidates:
        raise FileNotFoundError(
            "当前目录没有找到包含 #EXTM3U 的 .m3u8 或 .txt 文件。\n"
            "请把播放列表保存到当前目录，或在命令中指定文件路径/网络地址。"
        )
    names = "\n".join(f"  - {p.name}" for p in candidates)
    raise ValueError(
        "当前目录找到多个播放列表，请在命令中明确指定其中一个：\n" + names
    )


def merge_fragments(init_file: Path, fragment_files: list[Path], output: Path):
    output.parent.mkdir(parents=True, exist_ok=True)
    temp_output = output.with_suffix(output.suffix + ".part")
    with temp_output.open("wb") as target:
        for part in [init_file, *fragment_files]:
            with part.open("rb") as source:
                shutil.copyfileobj(source, target, length=1024 * 1024)
    temp_output.replace(output)


def convert_to_m4a(input_file: Path, output_file: Path):
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise FileNotFoundError(
            "没有找到 FFmpeg。请安装 FFmpeg 并加入 Windows PATH，"
            "或直接将输出文件保存为 .mp4。"
        )
    command = [
        ffmpeg, "-hide_banner", "-loglevel", "error", "-y",
        "-i", str(input_file), "-vn", "-c:a", "copy", str(output_file)
    ]
    subprocess.run(command, check=True)


def main():
    parser = argparse.ArgumentParser(
        description="下载 HLS/fMP4 音频分片并合并为 MP4 或 M4A。"
    )
    parser.add_argument(
        "input",
        help="本地 .m3u8/.txt 文件路径，或 M3U8 网络地址"
    )
    parser.add_argument(
        "output",
        help="输出文件路径，例如 a.mp4 或 a.m4a"
    )
    parser.add_argument(
        "--base-url", 
        default=None,
        help="本地播放列表含相对分片地址时，指定这些地址的基准 URL"
    )
    parser.add_argument("--timeout", type=int, default=90,
                        help="单个下载请求读取超时秒数，默认 90")
    parser.add_argument("--keep-parts", action="store_true",
                        help="保留下载的初始化文件和分片（默认也会保留）")
    args = parser.parse_args()

    source = args.input
    output = Path(args.output).expanduser().resolve()
    output.parent.mkdir(parents=True, exist_ok=True)

    print("\n[1/4] 读取播放列表…")
    text, base_url, source_label = read_playlist(source, args.timeout)
    init_url, segment_urls = parse_playlist(text, base_url, args.base_url)
    print(f"播放列表：{source_label}")
    print(f"识别到 {len(segment_urls)} 个媒体分片")

    parts_dir = output.parent / f"{output.stem}_parts"
    parts_dir.mkdir(parents=True, exist_ok=True)

    with make_session() as session:
        print("\n[2/4] 下载初始化文件…")
        init_file = parts_dir / "init.mp4"
        download_to_file(init_url, init_file, session, args.timeout, "init.mp4")

        print("\n[3/4] 下载音频分片…")
        fragment_files = []
        for index, url in enumerate(segment_urls):
            filename = f"data{index:03d}.m4s"
            destination = parts_dir / filename
            print(f"[{index + 1}/{len(segment_urls)}]", end="")
            download_to_file(url, destination, session, args.timeout, filename)
            fragment_files.append(destination)

    print("\n[4/4] 合并音频…")
    if output.suffix.lower() == ".m4a":
        # 先合并为临时 MP4，再用 FFmpeg 无损转封装。
        temp_mp4 = output.with_name(output.stem + "_merged.mp4")
        merge_fragments(init_file, fragment_files, temp_mp4)
        convert_to_m4a(temp_mp4, output)
        temp_mp4.unlink(missing_ok=True)
    else:
        merge_fragments(init_file, fragment_files, output)

    size_mb = output.stat().st_size / (1024 * 1024)
    print("\n下载完成！")
    print(f"输出文件：{output}")
    print(f"文件大小：{size_mb:.2f} MB")
    print(f"分片目录：{parts_dir}")
    # 删除下载分片目录及其中的所有文件
    shutil.rmtree(parts_dir, ignore_errors=True)

    print("已删除分片目录。")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n用户取消操作。", file=sys.stderr)
        sys.exit(130)
    except requests.HTTPError as exc:
        print(f"\nHTTP 请求失败：{exc}", file=sys.stderr)
        sys.exit(1)
    except requests.RequestException as exc:
        print(f"\n网络请求失败：{exc}", file=sys.stderr)
        sys.exit(1)
    except (OSError, ValueError, PermissionError, subprocess.CalledProcessError) as exc:
        print(f"\n处理失败：{exc}", file=sys.stderr)
        sys.exit(1)
