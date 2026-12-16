# -*- coding: utf-8 -*-
"""生成实验报告 docx"""
import os
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

BASE = r"D:\Document\University\Embedded Computing Technology\homework4"
CODE = os.path.join(BASE, "_code")
IMG1 = os.path.join(BASE, "1.jpg")
IMG2 = os.path.join(BASE, "2.png")
OUT  = os.path.join(BASE, "实验报告_树莓派MPU6050姿态解算与OpenGL可视化.docx")

doc = Document()

# ---------- 全局样式 ----------
def set_font(style_or_run, ascii_font, east_font, size=None, bold=None, color=None):
    f = style_or_run.font if hasattr(style_or_run, "font") else style_or_run
    f.name = ascii_font
    rpr = f.element.get_or_add_rPr()
    rfonts = rpr.find(qn('w:rFonts'))
    if rfonts is None:
        rfonts = OxmlElement('w:rFonts')
        rpr.append(rfonts)
    rfonts.set(qn('w:ascii'), ascii_font)
    rfonts.set(qn('w:hAnsi'), ascii_font)
    rfonts.set(qn('w:eastAsia'), east_font)
    if size is not None:
        f.size = Pt(size)
    if bold is not None:
        f.bold = bold
    if color is not None:
        f.color.rgb = color

normal = doc.styles['Normal']
set_font(normal, 'Times New Roman', '宋体', 11)
normal.paragraph_format.space_after = Pt(4)
normal.paragraph_format.line_spacing_rule = WD_LINE_SPACING.MULTIPLE
normal.paragraph_format.line_spacing = 1.3

for name, sz in [('Heading 1', 16), ('Heading 2', 13), ('Heading 3', 11.5)]:
    st = doc.styles[name]
    set_font(st, '黑体', '黑体', sz, bold=True)
    st.paragraph_format.space_before = Pt(10)
    st.paragraph_format.space_after = Pt(6)

# 页边距
for sec in doc.sections:
    sec.left_margin = Inches(0.9)
    sec.right_margin = Inches(0.9)
    sec.top_margin = Inches(0.9)
    sec.bottom_margin = Inches(0.9)

# ---------- 辅助函数 ----------
def h1(t):
    doc.add_heading(t, level=1)

def h2(t):
    doc.add_heading(t, level=2)

def h3(t):
    doc.add_heading(t, level=3)

def para(t, bold=False, align=None, indent=True):
    p = doc.add_paragraph()
    run = p.add_run(t)
    run.bold = bold
    if align is not None:
        p.alignment = align
    if indent:
        p.paragraph_format.first_line_indent = Pt(22)  # 首行缩进2字符
    return p

def bullet(t):
    p = doc.add_paragraph(style='List Bullet')
    p.add_run(t)
    return p

def code_para(text):
    """等宽代码段落，浅灰底纹"""
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.line_spacing = 1.0
    run = p.add_run(text)
    set_font(run, 'Consolas', '新宋体', 8.5)
    # 底纹
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), 'F2F2F2')
    p._p.get_or_add_pPr().append(shd)
    return p

def add_code_file(path, title):
    h3(title)
    with open(path, encoding='utf-8') as f:
        lines = f.read().split('\n')
    # 去掉结尾空行
    while lines and lines[-1] == '':
        lines.pop()
    for ln in lines:
        code_para(ln if ln else ' ')

def add_table(headers, rows, widths=None):
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = 'Table Grid'
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    hdr = t.rows[0].cells
    for i, htext in enumerate(headers):
        hdr[i].text = ''
        r = hdr[i].paragraphs[0].add_run(htext)
        r.bold = True
        set_font(r, '黑体', '黑体', 9.5)
        # 表头底纹
        tcPr = hdr[i]._tc.get_or_add_tcPr()
        shd = OxmlElement('w:shd')
        shd.set(qn('w:val'), 'clear'); shd.set(qn('w:color'), 'auto'); shd.set(qn('w:fill'), 'D9E2F3')
        tcPr.append(shd)
    for row in rows:
        cells = t.add_row().cells
        for i, ctext in enumerate(row):
            cells[i].text = ''
            r = cells[i].paragraphs[0].add_run(ctext)
            set_font(r, 'Times New Roman', '宋体', 9.5)
    if widths:
        for i, w in enumerate(widths):
            for row in t.rows:
                row.cells[i].width = Inches(w)
    return t

def add_image(path, caption, width_in):
    doc.add_picture(path, width=Inches(width_in))
    doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(caption)
    r.bold = True
    set_font(r, '黑体', '黑体', 9.5)

# =========================================================
# 封面
# =========================================================
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(120)
r = p.add_run('《嵌入式系统》实验报告')
set_font(r, '黑体', '黑体', 22, bold=True)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run('基于树莓派与 MPU6050 的姿态解算及 OpenGL 可视化')
set_font(r, '黑体', '黑体', 16, bold=True)

for label in ['姓名：__________  学号：__________  班级：__________',
              '实验日期：__________  指导教师：__________']:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(10)
    r = p.add_run(label)
    set_font(r, '宋体', '宋体', 12)

doc.add_page_break()

# =========================================================
# 一、实验目的
# =========================================================
h1('一、实验目的')
for s in [
    '1. 掌握树莓派（Raspberry Pi）嵌入式开发板的系统镜像烧录、远程登录（SSH）与 Linux 交叉开发环境的搭建方法；',
    '2. 理解 MPU6050 六轴 MEMS 传感器（三轴加速度计 + 三轴陀螺仪）的工作原理，以及片内 DMP（数字运动处理器）完成姿态融合、滤波的机制；',
    '3. 掌握官方 eMPL 库（Embedded Motion Driver 6.1）的三层架构（HAL/SAL/MPL），学会调用其 API 完成 DMP 固件加载、传感器初始化与姿态数据读取；',
    '4. 掌握在 Linux 用户空间使用纯 POSIX 接口（open / ioctl）实现 I2C 总线通信的方法，理解 I2C 读写时序；',
    '5. 掌握多线程编程与互斥锁（pthread_mutex）解决共享数据竞态的方法；',
    '6. 掌握基于 OpenGL / freeglut 的三维姿态实时可视化方法，加深对四元数与旋转矩阵的理解。',
]:
    p = doc.add_paragraph(style='List Number')
    p.add_run(s)

# =========================================================
# 二、实验原理
# =========================================================
h1('二、实验原理')

h2('2.1 MPU6050 与 DMP 数字运动处理器')
para('MPU6050 是 InvenSense 公司推出的一款六轴惯性测量单元（IMU），内部集成三轴加速度计、三轴陀螺仪以及温度传感器，通过 I2C 或 SPI 接口与主控通信。其最大特色是片内集成了 DMP（Digital Motion Processor，数字运动处理器）。DMP 是一个可编程协处理器，能够接收加速度计与陀螺仪的原始数据，在芯片内部完成数据滤波与姿态融合（姿态解算），直接通过 I2C 接口向主控输出四元数等姿态数据，姿态解算频率最高可达 200 Hz。这样就把耗时的姿态解算任务从主控 CPU 卸载到传感器芯片上，显著降低了主控的运算负担。')

h2('2.2 Motion Driver 6.1（eMPL）分层架构')
para('Motion Driver 6.1 是 InvenSense 官方发布的高度集成、工业级可靠的嵌入式运动传感驱动 SDK，采用三层架构：')
bullet('硬件抽象层 HAL（Hardware Abstract Layer）：严格封装 I2C（标准模式 100 kHz / 快速模式 400 kHz）与 SPI 总线驱动逻辑，屏蔽不同 MCU 平台差异，向上提供统一的 read_reg / write_reg、read_fifo、set_int_level 等接口；')
bullet('传感器抽象层 SAL（Sensor Abstract Layer）：负责 MPU 系列芯片特有的寄存器映射管理、电源模式切换（LPF 带宽、陀螺量程 FS_SEL、加速度量程 AFS_SEL）、自检（Self-Test）流程执行、FIFO 缓冲区管理及 DMP 协处理器固件加载与指令配置；')
bullet('运动处理层 MPL（Motion Processing Library）：集成 InvenSense 的 eMD 算法引擎，支持实时 6 轴/9 轴融合姿态解算，输出四元数（Quaternion）、欧拉角（Roll/Pitch/Yaw）、旋转矩阵、线性加速度、重力向量等。')
para('驱动库通过条件编译开关和宏定义适配不同平台（Linux、STM32、Arduino 等）。本实验通过 MOTION_DRIVER_TARGET_LINUX 宏启用 Linux 平台支持，从而可以在本地 Linux 环境编译通过后再到树莓派上运行。')

h2('2.3 I2C 通信与纯 POSIX 实现')
para('I2C 总线由 SDA（数据线）与 SCL（时钟线）两根线构成，采用主从结构，每个从机具有唯一地址。MPU6050 的从机地址由 AD0 引脚电平决定：AD0 接地时为 0x68，接 3.3V 时为 0x69，本实验 AD0 接地，地址为 0x68。')
para('在 Linux 系统中，I2C 总线由内核 i2c-dev 驱动提供，用户空间通过设备节点 /dev/i2c-N 访问。传统做法常借助 wiringPi 等第三方库，而本实验使用纯 POSIX 系统调用实现：')
bullet('open("/dev/i2c-1", O_RDWR) 打开 I2C 设备节点；')
bullet('ioctl(fd, I2C_RDWR, &xfer) 执行一次完整的 I2C 传输。')
para('一次 I2C 写操作的消息格式为 [寄存器地址 | 数据0 | 数据1 ...]；一次读操作则用两条消息组合成原子 burst 传输（先写寄存器地址，再带重复起始位读数据），避免传输过程中被其他操作打断。')

h2('2.4 四元数与欧拉角')
para('DMP 输出的是 Q30 格式的定点四元数（实际浮点值 = 整数 / 2³⁰）。设四元数为 (q0, q1, q2, q3)，则与欧拉角（Roll 横滚、Pitch 俯仰、Yaw 偏航）的转换关系为：')
for f in ['pitch = arcsin(-2·q1·q3 + 2·q0·q2)',
          'roll  = arctan2(2·q2·q3 + 2·q0·q1,  -2·q1² - 2·q2² + 1)',
          'yaw   = arctan2(2·(q0·q3 + q1·q2),  q0² + q1² - q2² - q3²)']:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(f)
    set_font(r, 'Cambria Math', 'Cambria Math', 11)

h2('2.5 OpenGL 可视化原理')
para('扩展实验使用 freeglut + OpenGL 绘制一个长方体（示意传感器载体），通过将 DMP 输出的四元数转换成 3×3 旋转矩阵，再调用 glMultMatrixf 施加到模型上，使立方体实时跟随传感器的姿态转动。场景还包含地面网格、世界坐标轴和地面投影（阴影），并支持鼠标左键拖动旋转观察视角、滚轮缩放、按键切换显示等交互，便于直观地观察姿态变化。')

# =========================================================
# 三、实验环境
# =========================================================
h1('三、实验环境与工具')
add_table(
    ['类别', '名称 / 版本', '说明'],
    [
        ['硬件', '树莓派 Raspberry Pi（创乐博 CreatePi 集成板）', '主控平台，运行 Linux 系统'],
        ['传感器', 'MPU6050 六轴模块（InvenSense）', '含片内 DMP，I2C 从机地址 0x68'],
        ['操作系统', 'Raspberry Pi OS（Debian GNU/Linux 13）', '实验运行环境'],
        ['编译工具', 'build-essential、CMake（≥3.16）', 'C 语言构建'],
        ['I2C 工具', 'i2c-tools（i2cdetect / i2cget）', '总线扫描与寄存器预检'],
        ['图形依赖', 'freeglut3-dev、libglu1-mesa-dev、libgl1-mesa-dev、libgl1-mesa-dri', 'OpenGL 可视化（扩展实验）'],
        ['驱动库', 'eMPL 6.1（InvenSense Motion Driver）', 'DMP 驱动，MIT 开源'],
    ],
    widths=[1.2, 3.4, 1.8],
)

# =========================================================
# 四、硬件连接
# =========================================================
h1('四、硬件连接')
para('MPU6050 与树莓派 40-pin 排针的接线关系如下表所示。')
add_table(
    ['MPU6050', '树莓派引脚', '说明'],
    [
        ['VCC', '1 (3.3V)', '模块若自带 LDO 才可接 5V；裸芯片必须 3.3V'],
        ['GND', '6', '地'],
        ['SDA', '3 (GPIO2)', 'I2C1 SDA'],
        ['SCL', '5 (GPIO3)', 'I2C1 SCL'],
        ['AD0', '6 (GND)', '决定从机地址 = 0x68（接 3.3V 则变 0x69）'],
        ['INT', '不接', '本程序用轮询方式，不使用中断引脚'],
    ],
    widths=[1.2, 1.8, 3.4],
)
para('注意：本实验使用创乐博 CreatePi 集成板，无需杜邦线接线，但应注意排针线序，并防止树莓派裸板触碰金属造成短路。接线完成后即可上电，并通过 i2cdetect 命令确认 0x68 地址可见。')

# =========================================================
# 五、系统镜像烧录
# =========================================================
h1('五、系统镜像烧录')
for s in [
    '1. 下载官方烧录工具 Raspberry Pi Imager，以及 Raspberry Pi OS 镜像文件（国内可使用中科大 USTC 镜像源加速下载：mirrors.ustc.edu.cn）；',
    '2. 准备一张容量不小于 16 GB 的 microSD 卡，插入读卡器连接电脑；',
    '3. 打开 Raspberry Pi Imager，点击“选择操作系统”选择本地已下载的镜像文件（或在线选择 Raspberry Pi OS），点击“选择存储设备”选中 SD 卡；',
    '4. 点击“设置”，可预先配置主机名、用户名与密码、启用 SSH、配置 Wi-Fi 等（建议启用 SSH，便于后续远程登录与文件传输）；',
    '5. 点击“烧录”，等待镜像写入与校验完成；',
    '6. 将 SD 卡插入树莓派卡槽，连接电源启动，待系统启动完成后通过 SSH 远程登录。',
]:
    p = doc.add_paragraph(style='List Number')
    p.add_run(s)

# =========================================================
# 六、软件调试方法
# =========================================================
h1('六、软件调试方法')

h2('6.1 启用 I2C 接口')
add_code_file.__call__ if False else None
code_para('sudo raspi-config          # Interface Options → I2C → Enable')
code_para('sudo reboot')
para('也可以手动启用：在 /boot/firmware/config.txt（老系统为 /boot/config.txt）中添加 dtparam=i2c_arm=on，并确保 /etc/modules 中含有 i2c-dev。')
code_para('sudo usermod -aG i2c $USER   # 免 sudo 访问 I2C，之后需重新登录（或 newgrp i2c）')

h2('6.2 上电前检查传感器')
code_para('ls /dev/i2c-*            # 查看 I2C 设备节点')
code_para('lsmod | grep i2c         # 查看 I2C 内核模块')
code_para('i2cdetect -y 1           # 扫描 I2C 总线，应看到地址 0x68')
code_para('i2cget  -y 1 0x68 0x75    # 读取 WHO_AM_I 寄存器，应返回 0x68')
para('若 i2cdetect 中 0x68 位置显示 UU，表示该地址已被某个内核驱动占用；若 i2cget 返回不是 0x68，说明传感器芯片异常，DMP 无法正常运行。')

h2('6.3 获取源码并构建')
code_para('git clone https://gitee.com/galaxylin/raspberrypi-exp2026.git')
code_para('cd raspi_mpu6050 && mkdir build')
code_para('cmake -S . -B build -DCMAKE_BUILD_TYPE=Release')
code_para('cmake --build build -j4')
para('编译产物为 build/raspi_mpu6050。由于采用纯 POSIX 实现，可先在本地 Linux 环境编译验证，再到树莓派上编译运行。')

h2('6.4 运行')
code_para('./build/raspi_mpu6050                 # 默认 /dev/i2c-1，采样 100Hz，打印 10Hz')
code_para('./build/raspi_mpu6050 -p 50           # 打印 50Hz')
code_para('./build/raspi_mpu6050 -r 200 -p 20    # DMP 输出 200Hz，打印 20Hz')
code_para('./build/raspi_mpu6050 -g              # 打开 OpenGL 可视化窗口（扩展实验）')
code_para('./build/raspi_mpu6050 -z 5            # 初始相机距离 5（0.5~30）')
code_para('./build/raspi_mpu6050 -h              # 帮助')
para('运行参数说明：-d 指定 I2C 设备节点；-r 姿态刷新频率（有效范围 4~200 Hz）；-p 姿态打印频率；-g 打开 OpenGL 窗口；-z 窗口相机初始距离。')
para('注意：初始化时请保持传感器完全静止。零偏标定（硬件自检，或自检失败后的软件静态标定）都要求静止，整个初始化约需 2~3 秒；标定期间检测到运动时程序会给出警告。')

h2('6.5 常见问题与处理')
add_table(
    ['现象', '原因 / 处理方法'],
    [
        ['打不开 /dev/i2c-1', 'I2C 未启用或用户不在 i2c 组：raspi-config 开启后重启；usermod -aG i2c 后重新登录'],
        ['I2C 无响应', '先确认 i2cdetect -y 1 能看到 0x68；有别的进程占用总线时先停掉'],
        ['WHO_AM_I 不是 0x68', '芯片不是 MPU6050（兼容片无法跑 DMP）'],
        ['mpu_init 失败', '配置寄存器写失败：降速 i2c_arm_baudrate=100000，再查供电与排线'],
        ['硬件自检未通过', '不影响使用：程序自动退化为软件静态标定陀螺零偏'],
        ['DMP 固件写入/校验不通过', '芯片可能非正版或 I2C 误码：config.txt 中设 dtparam=i2c_arm=on,i2c_arm_baudrate=100000 后重启'],
        ['yaw 缓慢漂移', '正常现象：无磁力计，yaw 只能靠陀螺积分，DMP 的 GYRO_CAL 特性只能减缓不能消除'],
        ['roll/pitch 有固定偏差', '零偏未标定好或标定时传感器在动：重新上电并保持静止'],
    ],
    widths=[2.0, 4.4],
)

# =========================================================
# 七、程序代码及标注
# =========================================================
h1('七、程序代码及标注')
para('工程目录结构如下：')
code_para('raspi_mpu6050/')
code_para('├── main.c                   主程序（I2C HAL、DMP 初始化、采样/打印线程）')
code_para('├── main.h                   头文件（默认参数、错误码、Q30/RAD2DEG 定标）')
code_para('├── aux.h                    辅助函数（软件零偏标定、方向矩阵编码等）')
code_para('├── CMakeLists.txt           构建文件')
code_para('├── manual.md                实验说明')
code_para('└── motion_driver_6.1/       eMPL 6.1 官方驱动库（inv_mpu.c 等）')

h2('7.1 实验一：main.c（完整代码，含三处补全标注）')
para('main.c 需要补全三处关键逻辑，下文已用“【补全点 N】”注释标明：补全点 1 为 I2C 写缓冲区组装；补全点 2 为打印线程加锁读取共享姿态；补全点 3 为主线程运行采样线程并回收打印线程。')
add_code_file(os.path.join(CODE, 'exp1_main.c'), 'main.c')

h2('7.2 实验一：main.h')
add_code_file(os.path.join(CODE, 'exp1_main.h'), 'main.h')

h2('7.3 实验一：aux.h（辅助函数）')
add_code_file(os.path.join(CODE, 'exp1_aux.h'), 'aux.h')

h2('7.4 实验一：CMakeLists.txt')
add_code_file(os.path.join(CODE, 'exp1_CMakeLists.txt'), 'CMakeLists.txt')

h2('7.5 关键代码解析')
para('（1）I2C 写操作（补全点 1）：I2C 写消息的缓冲区由“寄存器地址 + 数据”两部分拼接而成。函数先将寄存器地址放入 buf[0]，再将长度为 length 的数据用 memcpy 拷贝到 buf+1，最后通过 i2c_msg 描述一条写消息，交给 i2c_do_rdwr 执行 ioctl。')
para('（2）I2C 读操作：采用两条 i2c_msg 组成原子 burst 传输——第一条消息（flags=0）写入 1 字节寄存器地址，第二条消息（flags=I2C_M_RD）读取 length 字节数据。内核会在两条消息之间自动插入“重复起始位”，保证“写地址→读数据”过程不被中断。')
para('（3）DMP 初始化 mpu_dmp_init()：依次完成 WHO_AM_I 校验（0x75 寄存器）、mpu_init 唤醒芯片并建立寄存器表、打开陀螺与加速度计、配置 FIFO、设置采样率、加载 DMP 固件 dmp_load_motion_driver_firmware、设置芯片安装方向、使能 DMP 特性（6 轴低功耗四元数、计步、Android 方向、原始加速度、校准陀螺、GYRO_CAL）、设置 FIFO 输出率、零偏标定，最后启动 DMP。')
para('（4）姿态读取 mpu_dmp_get_data()：一次抽干 FIFO 只保留最新一帧，避免溢出丢包；取出 Q30 定点四元数除以 2³⁰ 转浮点后，按公式转换为欧拉角。')
para('（5）线程同步（补全点 2）：采样线程（run_sampler）以 sample_hz 频率更新全局姿态 g_att，打印线程（printer_thread）以 print_hz 频率读取。两个线程通过互斥锁 g_att_lock 保护共享变量，打印线程加锁后整体拷贝 g_att，避免读到写了一半的“撕裂”数据。')
para('（6）主流程（补全点 3）：主线程创建打印线程后，自身执行 run_sampler 采样循环（即“主线程 + 一个打印线程”的模型）；当收到 SIGINT/SIGTERM 后 g_run 清零，采样循环退出，主线程 pthread_join 等待打印线程结束，最后关闭 I2C 设备。')

h2('7.6 实验二：main.c（扩展，-g 可视化）')
para('扩展实验在实验一基础上，新增 -g（打开 OpenGL 窗口）与 -z（相机距离）选项，并在采样循环中把最新姿态通过 gui_publish() 发布给 GUI 线程，其余逻辑与实验一一致。')
add_code_file(os.path.join(CODE, 'exp2_main.c'), 'main.c（gui 分支）')

h2('7.7 实验二：GUI/gui.h（可视化接口）')
add_code_file(os.path.join(CODE, 'exp2_gui.h'), 'gui.h')

h2('7.8 实验二：GUI/gui.c（freeglut 窗口 + 姿态立方体）')
add_code_file(os.path.join(CODE, 'exp2_gui.c'), 'gui.c')

h2('7.9 实验二：CMakeLists.txt（OpenGL 支持）')
add_code_file(os.path.join(CODE, 'exp2_CMakeLists.txt'), 'CMakeLists.txt（gui 分支）')

h2('7.10 可视化关键代码解析')
para('（1）姿态发布与快照：采样线程调用 gui_publish() 把最新姿态写入受互斥锁保护的快照 g_snap；GUI 定时器回调 take_snapshot() 取出最新帧，二者通过序号 seq 判断是否有新数据。')
para('（2）四元数转旋转矩阵 pose_matrix()：若四元数模长有效，按标准公式构造 3×3 旋转矩阵；否则退化为欧拉角（roll/pitch/yaw）构造矩阵。矩阵按 OpenGL 列主序排列，配合机体坐标到世界坐标的轴映射写入 m[16]。')
para('（3）场景渲染 scene_render()：用 gluLookAt 设置相机（方位角、俯仰角、距离），绘制地面网格、世界坐标轴、地面投影（阴影）与带三色面 + 棱线的立方体；立方体通过 glMultMatrixf(m) 施加姿态旋转矩阵。')
para('（4）窗口交互：GLUT 定时器约 62 fps 刷新，鼠标左键拖动旋转视角、滚轮缩放，按键 q/ESC 退出、r 复位视角、g/a/s 切换网格/坐标轴/阴影显示。退出时通过 gui_set_exit_hook 注册的回调把运行标志清零，采样与打印线程自然收尾。')

# =========================================================
# 八、实验结果
# =========================================================
h1('八、实验结果与分析')

h2('8.1 实验一：MPU6050 DMP 姿态解算（终端打印输出）')
para('运行 ./build/raspi_mpu6050 后，程序首先完成传感器初始化（WHO_AM_I 校验、DMP 固件加载、零偏自检/标定），随后采样线程以 100 Hz 从 DMP 读取四元数并转换为欧拉角，打印线程以 10 Hz 输出 roll/pitch/yaw。从终端输出可以看到：传感器静止时 roll、pitch 接近 0°；转动传感器时三个角度实时变化，且 yaw 因无磁力计存在缓慢漂移（属正常现象）。')
add_image(IMG2, '图 8-1  实验一结果：MPU6050 DMP 姿态数据终端打印输出', 4.4)

h2('8.2 实验二：OpenGL 姿态可视化')
para('切换到 gui 分支、安装 OpenGL 依赖并重新编译后，运行 ./build/raspi_mpu6050 -g 打开可视化窗口：一个三色长方体实时跟随传感器姿态转动，同时终端保留打印输出。窗口中可通过鼠标拖动旋转观察视角、滚轮缩放，从任意角度直观观察传感器的横滚、俯仰与偏航变化。')
add_image(IMG1, '图 8-2  实验二结果：实验平台运行效果（OpenGL 姿态立方体随 MPU6050 实时转动）', 5.8)

para('实验结果表明：借助 MPU6050 片内 DMP 与官方 eMPL 6.1 驱动，树莓派无需自行实现复杂的姿态解算算法，仅通过 I2C 读取 FIFO 即可获得稳定、实时的姿态数据；再结合 OpenGL 可视化，可以直观、形象地展示传感器姿态的变化过程，验证了方案的可行性与正确性。')

# =========================================================
# 九、实验总结
# =========================================================
h1('九、实验总结')
for s in [
    '1. 本实验完成了“树莓派 + MPU6050 + 官方 eMPL 6.1 驱动”的姿态解算系统，由 MPU6050 片内 DMP 完成姿态融合与滤波，树莓派仅通过 I2C 读取 FIFO 并进行数据转换与打印，大幅降低了主控的运算负担；',
    '2. 通过纯 POSIX（open + ioctl(I2C_RDWR)）实现 I2C 读写，深入理解了 I2C 总线的消息格式（写为“寄存器地址 + 数据”，读为“写地址 + 重复起始 + 读数据”的原子 burst 传输），摆脱了对 wiringPi 等第三方库的依赖，且可跨平台编译；',
    '3. 通过多线程编程（采样线程 + 打印线程）并配合互斥锁解决共享变量竞态，加深了对线程同步与临界区保护的理解；',
    '4. 在扩展实验中，利用四元数 → 旋转矩阵 → glMultMatrixf 的变换链，用 OpenGL/freeglut 实现了姿态的实时三维可视化，直观展示了传感器姿态变化；',
    '5. 掌握了嵌入式 Linux 的完整调试流程：镜像烧录、SSH 远程登录、I2C 接口启用、i2cdetect/i2cget 预检、cmake 构建与常见故障排查。',
]:
    p = doc.add_paragraph(style='List Number')
    p.add_run(s)

# =========================================================
# 附：参考资料
# =========================================================
h1('附：主要参考资料')
for ref in [
    '[1] InvenSense. MPU-6000 and MPU-6050 Product Specification / Register Map. InvenSense Inc.',
    '[2] InvenSense. Embedded MotionDriver 6.1 (eMPL) 官方驱动源码，https://github.com/invenSense/motion_driver_6.1',
    '[3] 实验仓库源码与说明，https://gitee.com/galaxylin/raspberrypi-exp2026.git（含 manual.md）',
    '[4] 课程课件：《【实验说明】嵌入式_树莓派 MPU6050.pptx》《【扩展实验说明】嵌入式_树莓派 OpenGL.pptx》',
    '[5] Raspberry Pi 官方文档（Imager 与系统烧录），https://www.raspberrypi.com/documentation/',
    '[6] 中国科学技术大学开源镜像站（Raspberry Pi OS Images），https://mirrors.ustc.edu.cn/',
    '[7] Khronos Group. OpenGL 2.1 / GLUT 参考手册，https://www.opengl.org/documentation/',
]:
    p = doc.add_paragraph()
    r = p.add_run(ref)
    set_font(r, 'Times New Roman', '宋体', 10)

doc.save(OUT)
print('已生成：', OUT)
