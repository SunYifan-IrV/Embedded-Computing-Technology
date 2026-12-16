# -*- coding: utf-8 -*-
"""生成 Word 版实验报告（嵌入源代码、运行输出与截图）。"""
from docx import Document
from docx.shared import Pt, RGBColor, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

BODY_EA = "微软雅黑"   # 正文中文字体
BODY_ASCII = "Times New Roman"
CODE_ASCII = "Consolas"
CODE_EA = "宋体"      # 代码块中文字体（含制表符/箭头等图形）

def set_run_font(run, ascii_font, ea_font, size=None, bold=None, color=None):
    run.font.name = ascii_font
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.get_or_add_rFonts()
    rfonts.set(qn("w:eastAsia"), ea_font)
    if size is not None:
        run.font.size = Pt(size)
    if bold is not None:
        run.font.bold = bold
    if color is not None:
        run.font.color.rgb = RGBColor(*color)

def shade(paragraph, fill="F2F2F2"):
    ppr = paragraph._p.get_or_add_pPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:fill"), fill)
    ppr.append(shd)

def add_heading(doc, text, level):
    p = doc.add_heading(level=level)
    r = p.add_run(text)
    set_run_font(r, BODY_ASCII, BODY_EA, size={1:16, 2:14, 3:12}.get(level, 12),
                 bold=True, color=(0, 0, 0))
    return p

def add_para(doc, text, size=11, bold=False, align=None):
    p = doc.add_paragraph()
    r = p.add_run(text)
    set_run_font(r, BODY_ASCII, BODY_EA, size=size, bold=bold)
    if align is not None:
        p.alignment = align
    return p

def add_bullets(doc, items):
    for it in items:
        p = doc.add_paragraph(style="List Bullet")
        r = p.add_run(it)
        set_run_font(r, BODY_ASCII, BODY_EA, size=11)

def add_code_block(doc, text, size=9):
    """以等宽字体 + 浅灰底纹逐行添加代码块。"""
    for ln in text.split("\n"):
        p = doc.add_paragraph()
        r = p.add_run(ln if ln else " ")
        set_run_font(r, CODE_ASCII, CODE_EA, size=size)
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.space_before = Pt(0)
        shade(p)

def main():
    with open("fib_producer_consumer.c", "r", encoding="utf-8") as f:
        source = f.read()
    with open("run_output.txt", "r", encoding="utf-8") as f:
        output = f.read()

    doc = Document()

    # 标题
    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = title.add_run("多线程程序设计实验报告")
    set_run_font(r, BODY_ASCII, BODY_EA, size=20, bold=True)
    sub = doc.add_paragraph()
    sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = sub.add_run("—— 基于 Pthread 的斐波那契数列 生产者/消费者 模型（环形队列）")
    set_run_font(r, BODY_ASCII, BODY_EA, size=12, bold=False)

    # 一、实验目的
    add_heading(doc, "一、实验目的", 1)
    add_bullets(doc, [
        "掌握 Pthread（POSIX 线程）库的多线程编程方法。",
        "理解并实现经典的生产者—消费者问题。",
        "掌握环形队列（循环缓冲区）这一共享数据结构。",
        "掌握用互斥锁（mutex）+ 条件变量（condition variable）实现线程同步的方法。",
        "理解多线程程序在外部事件（键盘输入）触发下的协调终止流程。",
    ])

    # 二、实验内容
    add_heading(doc, "二、实验内容", 1)
    add_para(doc, "编写一个多线程程序，主程序创建三个线程：")
    add_bullets(doc, [
        "线程 1（生产者）：每隔 1 秒生成一个斐波那契数，放入容量为 50 的环形队列缓冲区；",
        "线程 2（消费者）：从缓冲区中一次读取 1 个数据，并打印到屏幕；",
        "线程 3（键盘）：接收键盘输入。",
    ])
    add_para(doc, "要求：用户按任意键后，线程 1 停止生成新的斐波那契数并终止；线程 2 取出缓冲区中所有剩余数据后终止；随后整个程序终止。缓冲区中的数据采用环形队列方式组织。")

    # 三、基本框架
    add_heading(doc, "三、程序设计基本框架", 1)
    add_para(doc, "程序采用经典的“生产者—消费者”模型，三个工作线程共享同一个环形队列缓冲区，主线程负责创建并回收（join）这三个线程。整体框架如下：")
    add_code_block(doc,
"""                     ┌─────────────────────────────────────────────┐
                     │              共享环形队列缓冲区              │
                     │   data[50]（head / tail / count / stop）      │
                     │        由 mutex + 两个条件变量保护            │
                     └──────┬──────────────────────────┬────────────┘
                            │ 写入(入队)               │ 读取(出队)
                            ▼                          ▼
              ┌──────────────────────┐    ┌──────────────────────┐
              │ 线程1 生产者          │    │ 线程2 消费者          │
              │ 每1s生成斐波那契数    │    │ 每次取1个并打印      │
              └──────────────────────┘    └──────────────────────┘

              ┌──────────────────────┐
              │ 线程3 键盘            │
              │ getchar() 等待输入    │
              │ 收到输入→置 stop=1   │
              │ 并唤醒所有等待线程    │
              └──────────────────────┘
                          │
                          └──► 主线程：pthread_create / pthread_join""")
    add_para(doc, "结束（停止）流程：", bold=True)
    add_bullets(doc, [
        "用户按任意键（回车）后，线程 3 的 getchar() 返回，置 buffer.stop = 1，并用 pthread_cond_broadcast 唤醒可能正在等待的生产者和消费者。",
        "线程 1（生产者）在下一次进入临界区时检查到 stop == 1，停止生成并退出。",
        "线程 2（消费者）继续读取，直到缓冲区为空且 stop == 1，此时所有数据已取完，退出。",
        "主线程 pthread_join 回收三个线程后，程序结束。",
    ])

    # 四、数据结构
    add_heading(doc, "四、数据结构设计：环形队列", 1)
    add_para(doc, "缓冲区采用环形队列（循环缓冲区），用一个定长数组 data[50] 配合两个游标实现“头尾相接”的队列，避免搬移数据：")
    add_code_block(doc,
"""#define BUFFER_SIZE 50

typedef struct {
    unsigned long long data[BUFFER_SIZE];  /* 数据数组，容量 50 */
    int head;    /* 队头下标：下一次读取的位置 */
    int tail;    /* 队尾下标：下一次写入的位置 */
    int count;   /* 当前缓冲区中的元素个数（用于判断空/满） */
    int stop;    /* 停止标志：1 表示生产者应停止生成 */
} RingBuffer;""")
    add_bullets(doc, [
        "入队：data[tail] = x; tail = (tail + 1) % BUFFER_SIZE; count++;",
        "出队：x = data[head]; head = (head + 1) % BUFFER_SIZE; count--;",
        "判空：count == 0；判满：count == BUFFER_SIZE。",
        "使用 count 计数变量可方便地区分“空”与“满”两种状态（若只用 head/tail 相等来判断，无法区分空与满）。",
    ])

    # 五、同步机制
    add_heading(doc, "五、同步机制设计", 1)
    add_para(doc, "由于三个线程会并发访问共享缓冲区，必须同步。程序使用以下同步原语：")
    tbl = doc.add_table(rows=4, cols=2)
    tbl.style = "Light Grid Accent 1"
    data_rows = [
        ("同步原语", "作用"),
        ("pthread_mutex_t mutex", "互斥锁，保证任一时刻只有一个线程访问缓冲区（互斥）"),
        ("pthread_cond_t not_full", "条件变量“缓冲区不满”，生产者满时等待，消费者取出数据后唤醒"),
        ("pthread_cond_t not_empty", "条件变量“缓冲区不空”，消费者空时等待，生产者写入数据后唤醒"),
    ]
    for i, (c1, c2) in enumerate(data_rows):
        for j, txt in enumerate((c1, c2)):
            cell = tbl.rows[i].cells[j]
            cell.text = ""
            r = cell.paragraphs[0].add_run(txt)
            set_run_font(r, BODY_ASCII, BODY_EA, size=10)
    add_para(doc, "生产者写数据流程：", bold=True)
    add_code_block(doc,
"""加锁 → 若缓冲区满且未停止：cond_wait(not_full) 等待
     → 若 stop==1：退出
     → 写入队尾，tail 后移，count++
     → cond_signal(not_empty) 唤醒消费者
     → 解锁 → 打印 → sleep(1) → 生成下一个数""")
    add_para(doc, "消费者读数据流程：", bold=True)
    add_code_block(doc,
"""加锁 → 若缓冲区空且未停止：cond_wait(not_empty) 等待
     → 若缓冲区空且 stop==1：退出（数据已取完）
     → 从队头读取，head 后移，count--
     → cond_signal(not_full) 唤醒生产者
     → 解锁 → 打印""")
    add_para(doc, "说明：pthread_cond_wait 会原子地释放互斥锁并挂起，被唤醒后重新获得锁，因此“检查条件 + 等待”必须放在 while 循环中，以防止虚假唤醒（spurious wakeup）和多生产者/消费者竞争导致的误判。")

    # 六、源代码
    add_heading(doc, "六、程序源代码", 1)
    add_code_block(doc, source)

    # 七、编译与运行
    add_heading(doc, "七、编译与运行", 1)
    add_para(doc, "编译命令（在 MinGW（Windows）或 Linux 下，使用 -pthread 选项链接 Pthread 库）：", bold=True)
    add_code_block(doc, "gcc fib_producer_consumer.c -o fib_producer_consumer -pthread")
    add_para(doc, "运行结果：运行后，生产者以约 1 秒间隔生成斐波那契数 1, 1, 2, 3, 5, 8, 13, 21, ...，消费者逐个读取并打印。按下回车后，程序依次输出停止信息并退出。")
    doc.add_picture("运行截图.png", width=Inches(4.8))
    doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    add_para(doc, "完整终端输出如下：", bold=True)
    add_code_block(doc, output)

    # 八、结果分析
    add_heading(doc, "八、实验结果分析", 1)
    add_bullets(doc, [
        "生产者与消费者通过环形队列协作，数据以 FIFO 顺序正确传递，无丢失、无重复、无越界。",
        "程序运行期间缓冲区从未满（消费者读取速度远快于生产者每秒 1 个），not_full 条件变量主要用于保证模型完整性；当生产快于消费时，生产者会正确阻塞等待。",
        "键盘线程收到输入后，通过 stop 标志 + pthread_cond_broadcast 协调三个线程有序退出：生产者先停，消费者取空缓冲区后停，最后主线程 join 结束，符合题目要求。",
        "由于 64 位无符号数 unsigned long long 可表示的斐波那契数有限（约到第 93 项），当序列足够长时会发生溢出，本实验数据规模较小，未出现溢出问题。",
    ])

    # 九、总结
    add_heading(doc, "九、实验总结", 1)
    add_para(doc, "通过本次实验，我掌握了以下内容：")
    add_bullets(doc, [
        "Pthread 库中 pthread_create、pthread_join、pthread_mutex_lock/unlock、pthread_cond_wait/signal/broadcast 等函数的使用；",
        "生产者—消费者模型的编程方法，以及环形队列（循环缓冲区）的实现；",
        "用互斥锁保护临界区、用条件变量实现“条件等待”与“唤醒”，从而避免忙等待（busy-wait）浪费 CPU；",
        "多线程程序协调终止的思路：用共享标志 + 条件变量广播，使各线程在安全点检查标志并退出，最后主线程回收所有线程资源。",
    ])

    doc.save("实验报告.docx")
    print("已生成 实验报告.docx")

if __name__ == "__main__":
    main()
