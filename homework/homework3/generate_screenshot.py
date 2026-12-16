# -*- coding: utf-8 -*-
"""把 run_output.txt 渲染成终端风格的运行截图 PNG。"""
from PIL import Image, ImageDraw, ImageFont

FONT_PATH = r"C:\Windows\Fonts\msyh.ttc"
FONT_SIZE = 17
LINE_H = 24          # 行高
PAD_X = 22           # 左右内边距
PAD_Y = 18           # 上下内边距
TITLE_H = 38         # 标题栏高度

BG = (18, 18, 18)            # 终端背景
TITLE_BG = (40, 40, 40)      # 标题栏背景
DEFAULT_FG = (212, 212, 212) # 默认文字
PROMPT_FG = (128, 128, 128)  # 提示文字

# 按前缀着色
def color_for(line):
    if line.startswith("[生产者]"):
        return (123, 201, 111)   # 绿色
    if line.startswith("[消费者]"):
        return (79, 193, 255)    # 蓝色
    if line.startswith("[键盘]"):
        return (220, 220, 170)   # 黄色
    if line.startswith("====="):
        return (229, 192, 123)   # 橙色
    if line.startswith("提示"):
        return PROMPT_FG
    return DEFAULT_FG

def main():
    with open("run_output.txt", "r", encoding="utf-8") as f:
        lines = [ln.rstrip("\n") for ln in f.readlines()]

    font = ImageFont.truetype(FONT_PATH, FONT_SIZE)
    title_font = ImageFont.truetype(FONT_PATH, FONT_SIZE - 1)

    # 计算正文最大宽度
    max_w = 0
    for ln in lines:
        w = font.getlength(ln)
        max_w = max(max_w, w)
    img_w = int(max_w + PAD_X * 2 + 40)
    img_h = TITLE_H + PAD_Y * 2 + LINE_H * len(lines) + 20

    img = Image.new("RGB", (img_w, img_h), BG)
    d = ImageDraw.Draw(img)

    # 标题栏
    d.rectangle([0, 0, img_w, TITLE_H], fill=TITLE_BG)
    title = "命令提示符 — fib_producer_consumer.exe"
    d.text((PAD_X, (TITLE_H - FONT_SIZE) // 2), title, font=title_font, fill=(230, 230, 230))
    # 右侧 — □ ×
    btns = "—  □  ×"
    bw = title_font.getlength(btns)
    d.text((img_w - bw - PAD_X, (TITLE_H - FONT_SIZE) // 2), btns, font=title_font, fill=(200, 200, 200))

    # 正文
    y = TITLE_H + PAD_Y
    for ln in lines:
        d.text((PAD_X, y), ln, font=font, fill=color_for(ln))
        y += LINE_H

    out = "运行截图.png"
    img.save(out)
    print(f"已生成 {out}  ({img_w}x{img_h})")

if __name__ == "__main__":
    main()
