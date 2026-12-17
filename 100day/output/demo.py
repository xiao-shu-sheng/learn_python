import os
import re
import sys
import shutil
import subprocess
from urllib.parse import urljoin, urlparse

import requests
from bs4 import BeautifulSoup

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
    ),
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
}

VIDEO_EXT = (
    ".mp4", ".webm", ".mkv", ".flv", ".mov",
    ".avi", ".m4v", ".ts", ".m3u8", ".mpd",
)

VIDEO_URL_RE = re.compile(
    r"""https?://[^\s"'<>\\]+?\.(?:mp4|webm|mkv|flv|mov|avi|m4v|ts|m3u8|mpd)(?:\?[^\s"'<>\\]*)?""",
    re.IGNORECASE,
)


def get_html(url, timeout=20):
    """获取网页 HTML 文本"""
    resp = requests.get(url, headers=HEADERS, timeout=timeout)
    resp.raise_for_status()
    if not resp.encoding or resp.encoding.lower() == "iso-8859-1":
        resp.encoding = resp.apparent_encoding
    return resp.text


def extract_video_urls(html, base_url):
    """从网页中提取视频地址"""
    urls = []

    def add(u):
        if not u:
            return
        u = str(u).strip().replace("\\/", "/")
        u = urljoin(base_url, u)
        if not u.startswith(("http://", "https://")):
            return
        if u not in urls:
            urls.append(u)

    soup = BeautifulSoup(html, "html.parser")

    for tag in soup.find_all(["video", "source"]):
        for attr in ("src", "data-src", "data-url", "data-original", "data-video"):
            add(tag.get(attr))

    for meta in soup.find_all("meta"):
        prop = (meta.get("property") or meta.get("name") or "").lower()
        if prop in (
            "og:video",
            "og:video:url",
            "og:video:secure_url",
            "twitter:player:stream",
        ):
            add(meta.get("content"))

    for tag in soup.find_all(["iframe", "embed"]):
        add(tag.get("src"))

    plain = html.replace("\\/", "/")
    for match in VIDEO_URL_RE.finditer(plain):
        add(match.group(0))

    def priority(u):
        low = u.lower()
        if ".mp4" in low:
            return 0
        if ".m3u8" in low:
            return 1
        if ".mpd" in low:
            return 2
        return 3

    urls.sort(key=priority)
    return urls


def safe_filename(url, index):
    """由 URL 生成安全的本地文件名"""
    name = os.path.basename(urlparse(url).path) or "video_%d" % index
    name = re.sub(r"[^\w\-.]+", "_", name)
    if not name.lower().endswith(VIDEO_EXT):
        name += ".mp4"
    return name


def download_hls(url, out_dir, index):
    """使用 ffmpeg 下载 m3u8 / mpd 流"""
    if shutil.which("ffmpeg") is None:
        raise RuntimeError("下载 m3u8/mpd 需要 ffmpeg，请先安装并加入 PATH")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "video_%d.mp4" % index)
    cmd = ["ffmpeg", "-y", "-loglevel", "warning", "-i", url, "-c", "copy", out_path]
    subprocess.run(cmd, check=True)
    return out_path


def download_file(url, out_dir, index):
    """流式下载普通视频文件"""
    os.makedirs(out_dir, exist_ok=True)
    dest = os.path.join(out_dir, safe_filename(url, index))
    tmp = dest + ".part"

    with requests.get(url, headers=HEADERS, stream=True, timeout=60, allow_redirects=True) as resp:
        resp.raise_for_status()
        ctype = (resp.headers.get("Content-Type") or "").lower()
        if "text/html" in ctype:
            raise RuntimeError("返回的是网页而不是视频文件")
        total = int(resp.headers.get("Content-Length") or 0)
        done = 0
        with open(tmp, "wb") as f:
            for chunk in resp.iter_content(chunk_size=256 * 1024):
                if not chunk:
                    continue
                f.write(chunk)
                done += len(chunk)
                if total:
                    print("\r进度: %5.1f%%  %.2f/%.2f MB" % (
                        done * 100.0 / total, done / 1048576.0, total / 1048576.0), end="")
                else:
                    print("\r已下载: %.2f MB" % (done / 1048576.0), end="")
        print()

    os.replace(tmp, dest)
    return dest


def download(url, out_dir, index):
    """按地址类型选择下载方式"""
    path = urlparse(url).path.lower()
    if path.endswith(".m3u8") or path.endswith(".mpd"):
        return download_hls(url, out_dir, index)
    return download_file(url, out_dir, index)


def main():
    if len(sys.argv) < 2:
        print("用法: python grab_video.py <网页地址> [输出目录]")
        sys.exit(1)

    page_url = sys.argv[1]
    out_dir = sys.argv[2] if len(sys.argv) > 2 else "videos"

    print("抓取网页: %s" % page_url)
    html = get_html(page_url)

    urls = extract_video_urls(html, page_url)
    if not urls:
        print("未在网页中找到视频地址")
        sys.exit(2)

    print("找到 %d 个候选视频地址:" % len(urls))
    for i, u in enumerate(urls, 1):
        print("  [%d] %s" % (i, u))

    for i, u in enumerate(urls):
        print("\n开始下载: %s" % u)
        try:
            saved = download(u, out_dir, i)
            print("已保存: %s" % saved)
        except Exception as exc:
            print("下载失败: %s" % exc)


if __name__ == "__main__":
    main()