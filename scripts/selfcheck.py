# -*- coding: utf-8 -*-
# © 2026 墨华章 (Mo Huazhang). All rights reserved.
# user-first-protocol v1.0.0 — User-First Protocol Attribution & Integrity License 1.0
# Keep this notice in any copy or derivative. https://github.com/wfzy268/user-first-protocol
"""selfcheck.py —— user-first-protocol 的机器自检器（G1 硬指标 + G2 自动项）

用法:
    python selfcheck.py <文件> [--report out.md] [--dur 70] [--size 1080x1920] [--fps 30] [--frames 2100]

按扩展名自动识别：.mp4/.mov/.mkv（视频）、.wav/.mp3/.m4a（音频）、.docx、.xlsx、.pptx、.png/.jpg/.jpeg/.webp（图片）。
输出：终端表格 + 可选 Markdown 报告。每条给「指标 / 判定 / 证据」；FAIL 项在结尾汇总，退出码 1 表示有 FAIL。
说明：G3（观感/审美）与 G0（事实）无法机器判定，脚本只输出 G3 所需的抽帧提示与 G2 的自动项，需人工按 references/self-check.md 勾选。
"""
import argparse, json, os, re, shutil, subprocess, sys, zipfile
from fractions import Fraction

FAIL = 0
ROWS = []


def row(gate, name, value, ok, note=""):
    global FAIL
    if ok is False:
        FAIL += 1
    ROWS.append((gate, name, str(value), "PASS" if ok else ("FAIL" if ok is False else "INFO"), note))


def find_ffmpeg():
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        pass
    for p in (shutil.which("ffmpeg"), r"C:\tmp\ffmpeg\ffmpeg.exe"):
        if p and os.path.exists(p):
            return p
    return None


def find_ffprobe():
    for p in (shutil.which("ffprobe"), os.environ.get("FFPROBE"), r"C:\tmp\ffprobe\ffprobe.exe"):
        if p and os.path.exists(p):
            return p
    return None


# ---------------------------------------------------------------- 视频
def check_video(path, args):
    ff, fp = find_ffmpeg(), find_ffprobe()
    size_mb = os.path.getsize(path) / 1048576
    row("G1", "文件大小", f"{size_mb:.1f} MiB", None)
    if not fp:
        row("G1", "ffprobe", "未找到", False, "把 ffprobe 加进 PATH，或设置环境变量 FFPROBE=...")
        return
    info = json.loads(subprocess.run([fp, "-v", "error", "-print_format", "json", "-show_format", "-show_streams", path],
                                     capture_output=True, text=True).stdout)
    dur = float(info["format"]["duration"])
    vs = [s for s in info["streams"] if s["codec_type"] == "video"]
    au = [s for s in info["streams"] if s["codec_type"] == "audio"]
    row("G1", "容器时长 s", f"{dur:.3f}", (abs(dur - args.dur) <= 0.05) if args.dur else None,
        f"期望 {args.dur}" if args.dur else "")
    if not vs:
        row("G1", "视频流", "缺失", False); return
    v = vs[0]
    w, h = int(v["width"]), int(v["height"])
    fr = v.get("r_frame_rate", "0/1")
    fps = float(Fraction(fr)) if "/" in fr else float(fr)
    nb = int(v.get("nb_frames", 0) or 0)
    row("G1", "视频编码/像素格式", f"{v['codec_name']} / {v.get('pix_fmt')}", None)
    row("G1", "分辨率", f"{w}x{h}", (f"{w}x{h}" == args.size) if args.size else None, f"期望 {args.size}" if args.size else "")
    row("G1", "帧率", f"{fps:.3f}", (abs(fps - args.fps) < 0.01) if args.fps else None)
    row("G1", "帧数", nb, (nb == args.frames) if (args.frames and nb) else None, f"期望 {args.frames}" if args.frames else "")
    if au:
        a = au[0]
        row("G1", "音轨", f"{a['codec_name']} {a.get('sample_rate')}Hz {a.get('channels')}ch", True)
    else:
        row("G1", "音轨", "缺失", False, "无音轨的 mp4 视为缺陷")
    # faststart：moov 是否在 mdat 之前
    with open(path, "rb") as f:
        head = f.read(4 * 1024 * 1024)
    i_mo, i_md = head.find(b"moov"), head.find(b"mdat")
    row("G1", "faststart（moov 在前）", (i_mo != -1 and (i_md == -1 or i_mo < i_md)), (i_mo != -1 and (i_md == -1 or i_mo < i_md)))
    if not ff:
        row("G1", "ffmpeg", "未找到，跳过逐帧与音频实测", False); return
    # 逐帧亮度
    p = subprocess.run([ff, "-v", "error", "-i", path, "-vf", "scale=135:240,format=gray", "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
    raw = p.stdout
    n = len(raw) // (135 * 240)
    if n == 0:
        row("G1", "逐帧扫描", "解码失败", False); return
    import numpy as np
    fr_arr = np.frombuffer(raw[: n * 135 * 240], np.uint8).reshape(n, 240, 135).astype("float32")
    means = fr_arr.mean(axis=(1, 2)); stds = fr_arr.std(axis=(1, 2))
    suspect = [(i, round(float(means[i]), 1), round(float(stds[i]), 1)) for i in range(n) if means[i] < 12 or stds[i] < 3.5]
    row("G1", "逐帧扫描：可疑帧（mean<12 或 std<3.5）", f"{len(suspect)} / {n}", len(suspect) == 0, str(suspect[:6]))
    row("G1", "亮度：最低 / 最高 / 均值", f"{means.min():.1f} / {means.max():.1f} / {means.mean():.1f}", means.min() >= 12)
    row("G1", "首帧：mean / std（>20 / >8）", f"{means[0]:.1f} / {stds[0]:.1f}", (means[0] > 20 and stds[0] > 8))
    row("G1", "末帧 mean（淡出不应黑）", f"{means[-1]:.1f}", means[-1] >= 12)
    # 音频实测
    # 注意：不能用 -ac 1（ffmpeg 立体声→单声道是 L+R 相加，会平白 +3 dB）；必须按原声道数解码后取均值
    p = subprocess.run([ff, "-v", "error", "-i", path, "-vn", "-f", "f32le", "-ac", "2", "-ar", "48000", "-"], stdout=subprocess.PIPE)
    st = np.frombuffer(p.stdout, np.float32)
    x = st.reshape(-1, 2).mean(axis=1) if st.size % 2 == 0 else st
    if x.size:
        rms = float((x.astype("float64") ** 2).mean() ** 0.5); pk = float(abs(x).max())
        db = 20 * np.log10(rms + 1e-12)
        row("G1", "音轨 RMS dBFS / 峰", f"{db:.2f} / {pk:.3f}", (-20.0 <= db <= -12.0) and pk <= 0.95, "目标 −18～−14 dBFS，峰 ≤0.95")
        sr = 48000; sec = len(x) // sr
        if sec >= 3:
            seg = x[: sec * sr].reshape(sec, sr)
            r = 20 * np.log10((seg.astype("float64") ** 2).mean(axis=1) ** 0.5 + 1e-12)
            silent = int((r < -45).sum())
            row("G1", "近静音秒数（< −45 dBFS）", f"{silent} / {sec}", silent <= max(1, int(sec * 0.05)), "首尾淡入淡出 1–2 秒属正常")


# ---------------------------------------------------------------- 音频
def check_audio(path, args):
    import wave, numpy as np
    with wave.open(path, "rb") as w:
        sr, ch, n = w.getframerate(), w.getnchannels(), w.getnframes()
        a = np.frombuffer(w.readframes(n), np.int16).astype("float64").reshape(-1, ch) / 32768.0
    dur = n / sr
    rms = float((a ** 2).mean() ** 0.5); pk = float(abs(a).max())
    row("G1", "时长 s", f"{dur:.3f}", (abs(dur - args.dur) <= 0.05) if args.dur else None)
    row("G1", "采样率/声道", f"{sr}Hz / {ch}ch", sr >= 44100)
    row("G1", "RMS dBFS / 峰", f"{20 * np.log10(rms + 1e-12):.2f} / {pk:.3f}", (-20 <= 20 * np.log10(rms + 1e-12) <= -12) and pk <= 0.95)
    row("G1", "DC 偏置", f"{abs(a.mean()):.5f}", abs(a.mean()) < 0.01)


# ---------------------------------------------------------------- zip 类
def _zip_text(path, name):
    with zipfile.ZipFile(path) as z:
        return z.read(name).decode("utf-8", "ignore")


PLACEHOLDER = re.compile(r"(TODO|TBD|XXX+|待补充|待补充|待填写|待填|占位|lorem ipsum|示例文本)", re.I)
DECLARED = re.compile(r"[〔\[【]\s*待补")


def _placeholder_scan(texts, gate="G2"):
    joined = "\n".join(texts)
    hits = PLACEHOLDER.findall(joined)
    declared = DECLARED.findall(joined)
    row(gate, "占位符（未声明的 TODO/待补/XXX）", f"{len(hits)} 处", len(hits) == 0, f"示例: {hits[:5]}" if hits else "")
    row(gate, "已声明占位〔待补：…〕", f"{len(declared)} 处", None, "需在交付说明中逐条列出")


def check_docx(path, args):
    try:
        doc = _zip_text(path, "word/document.xml")
    except Exception as e:
        row("G1", "docx 可打开", f"失败: {e}", False); return
    paras = re.findall(r"<w:p[ >].*?</w:p>", doc, flags=re.S)
    texts = []
    heads = 0
    for p in paras:
        t = "".join(re.findall(r"<w:t[^>]*>([^<]*)</w:t>", p))
        texts.append(t)
        if re.search(r'w:val=["\'][^"\' ]*(Heading|标题|Title)', p):
            heads += 1
    body = "".join(texts)
    cn = len(re.findall(r"[\u4e00-\u9fff]", body)); words = len(re.findall(r"[A-Za-z]+", body))
    row("G1", "段落数 / 标题数", f"{len([t for t in texts if t.strip()])} / {heads}", heads >= 1)
    row("G1", "字数（汉字 + 英文词）", f"{cn} + {words} = {cn + words}", None)
    tables = doc.count("<w:tbl>")
    row("G1", "表格数", tables, None)
    nonempty = [t.strip() for t in texts if t.strip()]
    dup = {t for t in nonempty if len(t) >= 20 and nonempty.count(t) > 1}
    row("G2", "重复长段（≥20 字且出现 ≥2 次）", f"{len(dup)} 段", len(dup) == 0, str(list(dup)[:2]))
    _placeholder_scan([body])
    row("G3", "观感/审美（版式、层级、结论可扫读）", "需人工", None, "按 document.md §7 与 self-check.md 十维表")


def check_xlsx(path, args):
    try:
        with zipfile.ZipFile(path) as z:
            names = z.namelist()
            sheets = [n for n in names if re.match(r"xl/worksheets/sheet\d+\.xml$", n)]
            ss = _zip_text(path, "xl/sharedStrings.xml") if "xl/sharedStrings.xml" in names else ""
            sheet_txt = "\n".join(_zip_text(path, s) for s in sheets)
    except Exception as e:
        row("G1", "xlsx 可打开", f"失败: {e}", False); return
    errs = re.findall(r"#(?:REF!|DIV/0!|NAME\?|VALUE!|N/A|NUM!|NULL!)", sheet_txt + ss)
    row("G1", "工作表数", len(sheets), len(sheets) >= 1)
    row("G1", "公式数（<f>）", len(re.findall(r"<f[ >]", sheet_txt)), None)
    row("G1", "错误值（#REF!/#DIV/0! 等）", f"{len(errs)} 处", len(errs) == 0, str(errs[:5]))
    row("G1", "合并单元格数", len(re.findall(r"<mergeCell ", sheet_txt)), None, "表头尽量不合并")
    row("G1", "行数（首个工作表）", sheet_txt.count("<row ") if len(sheets) == 1 else _zip_text(path, sheets[0]).count("<row "), None)
    _placeholder_scan([ss])


def check_pptx(path, args):
    try:
        with zipfile.ZipFile(path) as z:
            slides = sorted([n for n in z.namelist() if re.match(r"ppt/slides/slide\d+\.xml$", n)])
    except Exception as e:
        row("G1", "pptx 可打开", f"失败: {e}", False); return
    row("G1", "幻灯片数", len(slides), len(slides) >= 1)
    all_text = []
    empty = 0
    for s in slides:
        x = _zip_text(path, s)
        t = "".join(re.findall(r"<a:t>([^<]*)</a:t>", x))
        all_text.append(t)
        if not t.strip():
            empty += 1
    row("G2", "空页数（无任何文字）", empty, empty == 0, "纯图页请确认非误删")
    _placeholder_scan(all_text)


def check_image(path, args):
    try:
        from PIL import Image
        im = Image.open(path)
        row("G1", "格式/尺寸/模式", f"{im.format} {im.size[0]}x{im.size[1]} {im.mode}", True)
        if args.size:
            row("G1", "尺寸", f"{im.size[0]}x{im.size[1]}", f"{im.size[0]}x{im.size[1]}" == args.size)
    except Exception as e:
        row("G1", "图片读取", f"失败: {e}", False)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("path")
    ap.add_argument("--report", default=None)
    ap.add_argument("--dur", type=float, default=None, help="期望时长（秒）")
    ap.add_argument("--size", default=None, help="期望尺寸 如 1080x1920")
    ap.add_argument("--fps", type=float, default=None)
    ap.add_argument("--frames", type=int, default=None)
    args = ap.parse_args()
    path = args.path
    if not os.path.exists(path):
        print("文件不存在:", path); sys.exit(2)
    ext = os.path.splitext(path)[1].lower()
    if ext in (".mp4", ".mov", ".mkv", ".webm"):
        check_video(path, args)
    elif ext in (".wav", ".mp3", ".m4a", ".flac"):
        check_audio(path, args)
    elif ext == ".docx":
        check_docx(path, args)
    elif ext == ".xlsx":
        check_xlsx(path, args)
    elif ext == ".pptx":
        check_pptx(path, args)
    elif ext in (".png", ".jpg", ".jpeg", ".webp"):
        check_image(path, args)
    else:
        row("G1", "文件类型", f"未支持的扩展名 {ext}", None, "请人工检查或扩展 selfcheck.py")
    # 输出
    w = max([len(r[1]) for r in ROWS] + [10])
    print(f"\n自检对象: {path}\n")
    for g, n, v, ok, note in ROWS:
        print(f"[{ok:<4}] {g} | {n:<{w}} | {v}" + (f"  ({note})" if note else ""))
    print(f"\n结果: {'全部通过' if FAIL == 0 else f'{FAIL} 项 FAIL'}")
    if args.report:
        os.makedirs(os.path.dirname(os.path.abspath(args.report)), exist_ok=True)
        L = [f"# selfcheck 报告", "", f"- 文件：`{os.path.abspath(path)}`", f"- 大小：{os.path.getsize(path)} 字节",
             f"- 命令：`python scripts/selfcheck.py {os.path.basename(path)}`", "",
             "| 闸门 | 检查项 | 实测 | 判定 | 备注 |", "|---|---|---|---|---|"]
        for g, n, v, ok, note in ROWS:
            L.append(f"| {g} | {n} | {v} | {ok} | {note} |")
        L += ["", f"**自动检查结论：{'全部通过' if FAIL == 0 else f'{FAIL} 项 FAIL'}；G0 事实、G3 观感/审美需人工按 references/self-check.md 勾选。**", ""]
        open(args.report, "w", encoding="utf-8").write("\n".join(L))
        print("报告已写入:", args.report)
    sys.exit(1 if FAIL else 0)


if __name__ == "__main__":
    main()
