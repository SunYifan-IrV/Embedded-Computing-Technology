# -*- coding: utf-8 -*-
"""生成《ARM与RISC-V架构嵌入式处理器比较分析》读书报告 Word 文档。
正文：宋体 小四(12pt)，行距 1.3 倍；标题：黑体。"""

from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

SONG = '宋体'
HEI = '黑体'

def set_run_font(run, east=SONG, ascii_font='Times New Roman', size=12, bold=False):
    run.font.name = ascii_font
    run.font.size = Pt(size)
    run.font.bold = bold
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.find(qn('w:rFonts'))
    if rfonts is None:
        rfonts = OxmlElement('w:rFonts')
        rpr.append(rfonts)
    rfonts.set(qn('w:ascii'), ascii_font)
    rfonts.set(qn('w:hAnsi'), ascii_font)
    rfonts.set(qn('w:eastAsia'), east)

def set_first_line_indent_chars(p, chars=200):
    ppr = p._p.get_or_add_pPr()
    ind = ppr.find(qn('w:ind'))
    if ind is None:
        ind = OxmlElement('w:ind')
        ppr.append(ind)
    ind.set(qn('w:firstLineChars'), str(chars))
    ind.set(qn('w:firstLine'), '480')  # 2字符×12pt = 24pt = 480 twips

def add_body(doc, text, indent=True, align=WD_ALIGN_PARAGRAPH.JUSTIFY):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.line_spacing = 1.3
    pf.space_after = Pt(0)
    pf.space_before = Pt(0)
    pf.alignment = align
    if indent:
        set_first_line_indent_chars(p, 200)
    run = p.add_run(text)
    set_run_font(run, east=SONG, size=12, bold=False)
    return p

def add_heading1(doc, text):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.line_spacing = 1.3
    pf.space_before = Pt(12)
    pf.space_after = Pt(6)
    pf.alignment = WD_ALIGN_PARAGRAPH.LEFT
    run = p.add_run(text)
    set_run_font(run, east=HEI, ascii_font='Arial', size=15, bold=True)  # 小三
    return p

def add_heading2(doc, text):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.line_spacing = 1.3
    pf.space_before = Pt(6)
    pf.space_after = Pt(3)
    pf.alignment = WD_ALIGN_PARAGRAPH.LEFT
    run = p.add_run(text)
    set_run_font(run, east=HEI, ascii_font='Arial', size=12, bold=True)  # 小四加粗
    return p

def add_ref(doc, text):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.line_spacing = 1.3
    pf.space_after = Pt(0)
    pf.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    # 悬挂缩进
    ppr = p._p.get_or_add_pPr()
    ind = OxmlElement('w:ind')
    ind.set(qn('w:left'), '480')
    ind.set(qn('w:hanging'), '480')
    ppr.append(ind)
    run = p.add_run(text)
    set_run_font(run, east=SONG, size=10.5, bold=False)  # 五号
    return p

def set_cell(cell, text, bold=False, size=10.5, east=SONG):
    cell.text = ''
    p = cell.paragraphs[0]
    pf = p.paragraph_format
    pf.line_spacing = 1.15
    pf.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run(text)
    set_run_font(run, east=east, size=size, bold=bold)

def main():
    doc = Document()

    # 页面设置：A4，上下2.5cm，左右2.6cm
    sec = doc.sections[0]
    sec.page_width = Cm(21.0)
    sec.page_height = Cm(29.7)
    sec.top_margin = Cm(2.5)
    sec.bottom_margin = Cm(2.5)
    sec.left_margin = Cm(2.6)
    sec.right_margin = Cm(2.6)

    # 默认样式兜底
    style = doc.styles['Normal']
    style.font.name = 'Times New Roman'
    style.font.size = Pt(12)
    style.element.rPr.rFonts.set(qn('w:eastAsia'), SONG)

    # ============ 标题 ============
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pf.line_spacing = 1.3
    pf.space_after = Pt(4)
    run = p.add_run('ARM与RISC-V架构嵌入式处理器比较分析')
    set_run_font(run, east=HEI, ascii_font='Arial', size=20, bold=True)  # 二号

    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pf.line_spacing = 1.3
    pf.space_after = Pt(10)
    run = p.add_run('——以全志 A733 与奕斯伟 EIC7700X 为例')
    set_run_font(run, east=HEI, ascii_font='Arial', size=14, bold=False)  # 四号

    # ============ 摘要 ============
    add_heading2(doc, '摘  要')
    add_body(doc, '嵌入式处理器是嵌入式系统的计算核心，其指令集架构（ISA）的演进深刻影响着产业格局。ARM 架构凭借成熟的 IP 授权生态长期占据主导地位，而开源开放的 RISC-V 架构近年来在嵌入式与边缘 AI 领域快速崛起。本文选取分别代表两大阵营、于 2024 年底至 2025 年发布并进入规模商用的两款新一代嵌入式处理器——基于 ARM 架构的全志 A733 与基于 RISC-V 架构的奕斯伟 EIC7700X，从处理器架构、主频、核数与计算能力（性能），GPU 等模块的集成度，内存与外设接口，以及软件支持四个维度进行比较分析。分析表明：全志 A733 凭借 ARM 成熟生态、8 核异构设计与完善的显示多媒体能力，在消费类嵌入式终端（平板、机顶盒等）上综合占优；而奕斯伟 EIC7700X 凭借 RISC-V 开源可定制特性与高达 19.95 TOPS 的自研 NPU，在边缘 AI 视觉与工业场景中展现出突出的 AI 算力优势。两者分别代表了当前嵌入式处理器在“成熟生态”与“开源自主”两条路径上的发展方向。')

    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.line_spacing = 1.3
    pf.space_after = Pt(8)
    run = p.add_run('关键词：')
    set_run_font(run, east=HEI, size=12, bold=True)
    run = p.add_run('ARM；RISC-V；嵌入式处理器；全志 A733；奕斯伟 EIC7700X；边缘 AI')
    set_run_font(run, east=SONG, size=12, bold=False)

    # ============ 一、引言 ============
    add_heading1(doc, '一、引言')
    add_body(doc, '嵌入式处理器（Embedded Processor）是指嵌入到各类设备系统中、针对特定应用领域进行优化的处理器芯片，广泛用于消费电子、工业控制、汽车电子、智能家居、边缘计算等领域。作为嵌入式系统的核心，处理器的性能、功耗、成本与生态直接决定了终端产品的竞争力。')
    add_body(doc, '从指令集架构（ISA）角度看，当前嵌入式处理器市场呈现“ARM 一家独大、RISC-V 加速追赶”的格局。ARM 架构由 Arm 公司以 IP 授权模式运营，自 20 世纪 90 年代以来逐步建立起覆盖从微控制器（Cortex-M）、实时处理器（Cortex-R）到应用处理器（Cortex-A）的完整产品线，其生态成熟、软件（尤其是 Android 与 Linux）支持完善。RISC-V 架构则于 2010 年由加州大学伯克利分校提出，采用开源、免授权费、模块化可扩展的指令集设计理念，允许厂商根据需求自定义扩展指令，近年来在全球（尤其在中国）得到迅猛发展，被视为实现处理器自主可控、打破生态垄断的重要技术路线。')
    add_body(doc, '2025 年以来，两大架构在嵌入式与边缘 AI 领域密集推出新一代产品：ARM 阵营的全志、瑞芯微、NXP 等厂商推出多款面向 AIoT 的新 SoC；RISC-V 阵营的奕斯伟、玄铁、赛昉、进迭时空等也相继发布高性能产品，RISC-V 生态在 Linux 发行版、工具链、开发板等方面持续完善。在此背景下，选取一款 ARM 与一款 RISC-V 的代表性嵌入式处理器进行横向比较，对于理解两种架构的技术特点与发展趋势具有重要意义。')

    # ============ 二、选型与概述 ============
    add_heading1(doc, '二、选型依据与两款处理器概述')
    add_heading2(doc, '（一）选型依据')
    add_body(doc, '本文选取的对比对象为：基于 ARM 架构的全志 A733 与基于 RISC-V 架构的奕斯伟 EIC7700X。选择依据主要有三点：其一，两款芯片均于 2024 年底至 2025 年发布并进入规模商用，属于“2025 年以来”的新一代嵌入式处理器；其二，两者同属面向边缘 AI/AIoT 领域的应用级 SoC，均集成 CPU、GPU、NPU 与丰富的多媒体及外设接口，定位相近、可比性强；其三，两者分别由各自阵营的代表性厂商（全志科技、奕斯伟计算）推出，且均已有成熟的开发板与操作系统支持，资料翔实、可验证。')
    add_heading2(doc, '（二）ARM 阵营代表：全志 A733')
    add_body(doc, '全志 A733 是珠海全志科技于 2024 年 12 月发布、2025 年实现规模商用的八核 AIoT 应用处理器。其 CPU 采用 4 个 Cortex-A76 大核加 4 个 Cortex-A55 小核的“大小核”异构设计，基于 ARMv8.2-A 架构；集成 Arm Mali-G57 GPU、约 3 TOPS 算力的自研 NPU 以及视频编解码单元（VPU）。A733 支持最高 16GB 的 LPDDR5/LPDDR4x 内存，原生支持 Android 15 与 Linux，主要面向平板电脑、智能机顶盒、教育平板、智能显示与 AIoT 终端。2025 年，基于 A733 的瑞莎 Cubie A7A、Orange Pi Zero 4、Banana Pi BPI-M8 等单板计算机相继发布，标志着该芯片进入大规模商用阶段。')
    add_heading2(doc, '（三）RISC-V 阵营代表：奕斯伟 EIC7700X')
    add_body(doc, '奕斯伟 EIC7700X 是北京奕斯伟计算于 2024 年 6 月发布的 RISC-V 边缘 AI SoC，2025 年其软硬件生态走向成熟并实现规模商用。其 CPU 采用 4 个 SiFive P550 高性能 64 位 RISC-V 内核，符合 RVA22 应用级 Profile；集成高达 19.95 TOPS（INT8）的自研 NPU 与 Imagination B 系列 GPU，面向边缘 AI 视觉、网络视频录像（NVR）、机器人、工业网关等应用。2025 年，SiFive 基于 EIC7700X 推出 HiFive Premier P550 开发平台，Milk-V 推出 Megrez 主板，Pine64 推出 StarPro64 单板机，奕斯伟与 Canonical 合作推出获 Ubuntu 24.04 官方支持的 EBC77 开发板，并成功在 EIC77 系列上运行 DeepSeek 大模型，显著推动了 RISC-V 在边缘 AI 领域的落地。')

    # ============ 三、性能 ============
    add_heading1(doc, '三、性能对比分析')
    add_heading2(doc, '（一）处理器架构对比')
    add_body(doc, '全志 A733 采用 ARMv8.2-A 架构，由 Cortex-A76 与 Cortex-A55 两类内核构成。其中 Cortex-A76 是 Arm 的高性能大核，采用 4 发射、深度乱序执行（OoO）微架构，具备大容量缓存与优秀的单线程性能；Cortex-A55 则是高能效小核，采用 2 发射、顺序执行的紧凑设计，功耗极低。二者通过 DynamIQ 共享单元（DSU）组成 big.LITTLE 异构系统，可在高性能与低功耗之间灵活调度，兼顾峰值性能与续航。')
    add_body(doc, '奕斯伟 EIC7700X 采用 RISC-V 架构，其 4 个 SiFive P550 内核为 64 位超标量乱序执行处理器，流水线 13 级、每周期可译码并发射 3 条指令（3-wide），符合 RVA22 应用级 Profile 并支持 RV64GC 指令集（含乘除法扩展 M、原子操作 A、单双精度浮点 F/D、压缩指令 C）。与 Cortex-A76 相比，P550 的单核性能通常被认为处于 Cortex-A75 左右的水平。RISC-V 的模块化指令集设计允许在基础指令集之上按需添加扩展，P550 即通过这种机制实现定制，具备良好的可扩展性。')
    add_body(doc, '从指令集架构本身看，两者的核心差异在于：ARM 是闭源的商业授权模式，处理器厂商需向 Arm 公司购买 IP 许可，指令集不可修改；而 RISC-V 开源免费、允许自定义扩展，为处理器设计的自主可控提供了基础，但也带来了生态碎片化风险。此外，ARM 配套了成熟的 TrustZone 安全技术与调试跟踪体系，RISC-V 则以物理内存保护（PMP）、特权级机制以及日益完善的安全扩展作为对应方案。')
    add_heading2(doc, '（二）主频与核数对比')
    add_body(doc, '核数方面，全志 A733 为 8 核（4 大核 + 4 小核），奕斯伟 EIC7700X 为 4 核（均为高性能大核）。主频方面，A733 大核最高主频约 2.0 GHz 量级，小核主频略低；EIC7700X 的 P550 内核主频约 1.6 GHz。因此，在纯 CPU 多线程并行计算上，A733 凭借更多的核数占据优势；而 EIC7700X 的 4 个 P550 均为高性能乱序大核，单核能力不弱，但整体 CPU 吞吐量仍低于 8 核的 A733。')
    add_heading2(doc, '（三）计算能力对比')
    add_body(doc, '在通用计算能力上，全志 A733 的 8 核 Cortex-A76/A55 组合在多任务与多媒体场景下综合性能更强；奕斯伟 EIC7700X 的 4 核 P550 虽然核数较少、主频较低，但凭借 RISC-V 的高能效设计，在同等功耗下仍具备可观的标量计算能力。')
    add_body(doc, 'AI 计算能力是两者差异最显著的维度。A733 集成的自研 NPU 算力约 3 TOPS（INT8），主要满足轻量级的端侧 AI 需求，如语音交互、人脸识别、简单图像分类等。而 EIC7700X 集成的自研 NPU 算力高达 19.95 TOPS（INT8），并支持 INT4、INT8、INT16 与 FP16 等多种精度，可运行视觉检测、多路视频结构化分析，甚至端侧大模型（如 DeepSeek 蒸馏模型）等重负载 AI 任务。就 AI 算力而言，EIC7700X 约为 A733 的 6 倍以上，这正是 RISC-V 阵营在边缘 AI 领域“以 NPU 差异化突围”的典型体现。')

    # ============ 四、集成度 ============
    add_heading1(doc, '四、集成度对比分析')
    add_heading2(doc, '（一）图形处理器（GPU）')
    add_body(doc, '全志 A733 集成 Arm Mali-G57 GPU。Mali-G57 基于 Valhall 架构，支持 OpenGL ES 3.2、Vulkan 1.1 等主流图形 API，能够满足平板、机顶盒等设备对图形渲染与 UI 流畅度的需求。奕斯伟 EIC7700X 则集成 Imagination B 系列 GPU（BXE-4-32），同样支持 OpenGL ES 与 Vulkan 等 API。由于 EIC7700X 定位边缘 AI/工业场景，其 GPU 更多承担显示与轻量图形处理任务，图形性能并非其重点；而 A733 面向消费显示终端，GPU 配置相对更侧重图形体验。')
    add_heading2(doc, '（二）神经网络处理器（NPU）')
    add_body(doc, '如前所述，全志 A733 的 NPU 约 3 TOPS，奕斯伟 EIC7700X 的 NPU 达 19.95 TOPS。NPU 是两者集成度差异的核心：EIC7700X 将自研 NPU 作为核心卖点，配合 RISC-V CPU 完成“AI 算力卸载”，在有限功耗下实现了较高的 AI 推理性能，这也是其能够运行 DeepSeek 等大模型的关键。')
    add_heading2(doc, '（三）视频编解码与图像信号处理（VPU/ISP）')
    add_body(doc, '两者均集成视频编解码单元（VPU），支持 H.265/H.264 等主流格式的高清编解码，可满足多路视频流处理需求。A733 面向机顶盒/平板，在 4K/8K 级视频输出与显示子系统上配置完善；EIC7700X 则针对 NVR、智能视觉等场景优化，配合高算力 NPU 实现多路视频的实时 AI 分析。此外，两者均集成图像信号处理器（ISP），支持摄像头输入与图像增强。')
    add_heading2(doc, '（四）其他集成模块')
    add_body(doc, '除 CPU/GPU/NPU/VPU/ISP 外，两者均集成了丰富的片上模块：安全引擎（安全启动、加解密、可信执行环境）、电源管理单元（PMU）、音频编解码与 DSP、显示控制器、各类定时器与看门狗等。总体而言，A733 的集成度偏向“显示 + 多媒体 + 轻 AI”，EIC7700X 的集成度偏向“高 AI 算力 + 工业互联”，体现了 ARM 与 RISC-V 阵营在产品定位上的差异。')

    # ============ 五、内存与外设 ============
    add_heading1(doc, '五、内存与外设接口对比分析')
    add_heading2(doc, '（一）内存接口')
    add_body(doc, '全志 A733 支持 LPDDR5/LPDDR4x，最大容量 16GB，满足平板与机顶盒对高带宽内存的需求。奕斯伟 EIC7700X 支持 DDR5/LPDDR5，最大容量可达 32GB，内存容量上限更高，适合边缘服务器、多路视频缓存等大内存场景。在内存容量与扩展性上，EIC7700X 略占优势。')
    add_heading2(doc, '（二）存储接口')
    add_body(doc, '全志 A733 支持 eMMC 5.1、SPI NAND/NOR 等存储接口，覆盖主流嵌入式存储需求。奕斯伟 EIC7700X 同样支持 eMMC、SD 卡等，并可外接更大容量存储。两者在存储接口上均较为完善，差异不大。')
    add_heading2(doc, '（三）高速互联与网络接口')
    add_body(doc, '奕斯伟 EIC7700X 在高速扩展能力上更为突出：其提供 PCIe Gen3 通道（在 HiFive Premier P550 等平台上以 x16 插槽形式引出），可外接独立显卡、网卡或 NVMe 存储；同时提供双千兆以太网接口，适合网关、NVR 等网络密集型应用。全志 A733 同样提供 PCIe、USB 3.0 与千兆以太网（GMAC）接口，但 PCIe 通道与网络配置相对精简，更侧重终端设备的显示与连接需求。')
    add_heading2(doc, '（四）显示与多媒体接口')
    add_body(doc, '全志 A733 在显示接口上占优，支持 HDMI、eDP、MIPI DSI 等多种显示输出（部分平台如 Cubie A7A 还提供 HDMI 输入），契合其机顶盒/平板定位。奕斯伟 EIC7700X 也提供 HDMI 与 MIPI DSI 等显示接口，但显示功能相对基础。')
    add_heading2(doc, '（五）嵌入式外设')
    add_body(doc, '两者均提供丰富的嵌入式外设接口，包括 UART、I2C、SPI、PWM、GPIO、ADC 等；奕斯伟 EIC7700X 还集成了 CAN FD 等工业总线接口，进一步强化了其在工业与车载场景的适用性。总体来看，A733 的接口配置偏“消费电子与显示”，EIC7700X 的接口配置偏“工业互联与边缘计算”。')

    # ============ 六、软件支持 ============
    add_heading1(doc, '六、软件支持对比分析')
    add_heading2(doc, '（一）操作系统支持')
    add_body(doc, '全志 A733 原生支持 Android 15，并可运行 Linux（Debian/Ubuntu、Yocto 等），在消费级嵌入式领域软件生态成熟，可无缝接入 Android 应用生态。奕斯伟 EIC7700X 主要运行 Linux 系操作系统：奕斯伟与 Canonical 达成合作，Ubuntu 24.04 为其提供官方支持，此外还支持 Debian、OpenHarmony（鸿蒙开源版）、Fedora、Yocto 等。RISC-V 在服务器/桌面级 Linux 发行版上的支持已较为完善，但 Android 对 RISC-V 的适配仍在推进中，目前尚未形成与 ARM 同等成熟的移动应用生态。')
    add_heading2(doc, '（二）开发工具链')
    add_body(doc, 'ARM 拥有极其成熟的开发工具链生态，包括 ARM GCC、LLVM/Clang、Keil MDK、IAR、Arm Development Studio、丰富的调试探针与性能分析工具，以及海量的第三方库与文档。RISC-V 的工具链（GCC、LLVM、GDB、OpenOCD 等）近年来已实现上游主线化并趋于成熟，但在个别工具链组件、性能调优工具与商用 IDE 方面与 ARM 相比仍有差距。')
    add_heading2(doc, '（三）开发板与社区生态')
    add_body(doc, '全志 A733 拥有丰富的开发板与单板机资源，如瑞莎 Cubie A7A、Orange Pi Zero 4、Banana Pi BPI-M8、ArmSoM Sige6 等，社区活跃、资料齐全。奕斯伟 EIC7700X 的生态在 2025 年快速成型，代表性平台包括 SiFive HiFive Premier P550、Milk-V Megrez、Pine64 StarPro64 以及 Canonical EBC77 等，并成功适配 DeepSeek 模型，RISC-V 社区（riscv.org、GitHub 等）也在持续壮大。')
    add_heading2(doc, '（四）软件成熟度总结')
    add_body(doc, '总体而言，ARM 在软件支持上仍占明显优势，尤其体现在 Android 生态、商业工具链与海量现成软件方面；RISC-V 的软件生态在 Linux 领域已具备实用能力，并凭借开源、免授权费、指令集可定制的特性在自主可控场景下具备独特吸引力，正处于从“可用”迈向“好用”的快速追赶阶段。')

    # ============ 七、结论 ============
    add_heading1(doc, '七、综合比较与结论')
    add_body(doc, '综合以上四个维度的分析，可将两款处理器的关键指标归纳为表 1 所示的对比结果。')

    # 综合对比表
    table = doc.add_table(rows=12, cols=3)
    table.style = 'Table Grid'
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    headers = ['对比维度', '全志 A733（ARM）', '奕斯伟 EIC7700X（RISC-V）']
    data = [
        ('指令集架构', 'ARMv8.2-A', 'RISC-V RV64GC / RVA22'),
        ('CPU 内核', '4×Cortex-A76 + 4×Cortex-A55（8 核）', '4×SiFive P550（4 核）'),
        ('最高主频', '约 2.0 GHz（大核）', '约 1.6 GHz'),
        ('GPU', 'Arm Mali-G57', 'Imagination B 系列（BXE-4-32）'),
        ('NPU 算力', '约 3 TOPS（INT8）', '19.95 TOPS（INT8）'),
        ('内存', 'LPDDR5/LPDDR4x，最高 16GB', 'DDR5/LPDDR5，最高 32GB'),
        ('存储', 'eMMC 5.1、SPI NAND/NOR', 'eMMC、SD 卡等'),
        ('高速接口', 'PCIe、USB 3.0、千兆网', 'PCIe Gen3、USB 3.0、双千兆网'),
        ('显示接口', 'HDMI、eDP、MIPI DSI', 'HDMI、MIPI DSI'),
        ('操作系统', 'Android 15、Linux', 'Ubuntu 24.04、Debian、OpenHarmony 等'),
        ('典型应用', '平板、机顶盒、智能显示', '边缘 AI 视觉、NVR、工业网关'),
    ]
    for j, h in enumerate(headers):
        set_cell(table.rows[0].cells[j], h, bold=True, size=10.5, east=HEI)
    for i, row in enumerate(data, start=1):
        set_cell(table.rows[i].cells[0], row[0], bold=True, size=10.5, east=HEI)
        set_cell(table.rows[i].cells[1], row[1], bold=False, size=10.5, east=SONG)
        set_cell(table.rows[i].cells[2], row[2], bold=False, size=10.5, east=SONG)

    # 表注
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pf.line_spacing = 1.3
    pf.space_before = Pt(4)
    pf.space_after = Pt(6)
    run = p.add_run('表 1  全志 A733 与奕斯伟 EIC7700X 主要指标对比')
    set_run_font(run, east=SONG, size=10.5, bold=True)

    add_body(doc, '综合来看，全志 A733 与奕斯伟 EIC7700X 分别代表了 2025 年前后 ARM 与 RISC-V 两大架构在嵌入式处理器领域的典型产品。A733 凭借 ARM 成熟生态、8 核异构设计、完善的显示与多媒体能力，在平板、机顶盒、智能显示等消费类嵌入式终端中综合占优；EIC7700X 则凭借 RISC-V 的开源可定制特性、高达 19.95 TOPS 的自研 NPU 以及更强的工业互联与扩展能力，在边缘 AI 视觉、NVR、工业网关等场景中展现出差异化优势。')
    add_body(doc, '从发展趋势看，ARM 在生态成熟度与消费级市场的主导地位短期内仍难以撼动；但 RISC-V 凭借开源、免授权费、可定制与自主可控等优势，正在边缘 AI、工业控制、汽车电子等细分领域加速渗透，其软件生态的快速完善（尤其是主流 Linux 发行版与 AI 框架的适配）正在不断缩小与 ARM 的差距。可以预见，未来嵌入式处理器市场将呈现 ARM 与 RISC-V 长期并存、各有侧重、协同发展的格局，而“AI 算力”与“自主可控”将成为两大架构竞争的关键变量。')

    # ============ 参考文献 ============
    add_heading1(doc, '参考文献')
    refs = [
        '[1] CNX Software. Allwinner A733 octa-core Cortex-A76/A55 AI SoC supports up to 16GB RAM for Android 15 tablets and laptops[EB/OL]. (2024-12-06). https://www.cnx-software.com/2024/12/06/allwinner-a733-octa-core-cortex-a76-a55-ai-soc-supports-up-to-16gb-ram-for-android-15-tablets-and-laptops/.',
        '[2] CNX Software. ESWIN EIC7700X quad-core RISC-V SoC embeds 19.95 TOPS NPU for Edge AI vision applications[EB/OL]. (2024-06-19). https://www.cnx-software.com/2024/06/19/eswin-eic7700x-quad-core-risc-v-soc-embeds-19-95-tops-npu-for-edge-ai-vision-applications/.',
        '[3] CNX Software. HiFive Premier P550 mini-DTX motherboard features ESWIN EIC7700X RISC-V AI SoC, up to 32GB DDR5, a PCIe x16 slot[EB/OL]. (2024-10-21). https://www.cnx-software.com/2024/10/21/hifive-premier-p550-mini-dtx-motherboard-features-eswin-eic7700-risc-v-ai-soc-up-to-32gb-ddr5-a-pcie-x16-slot/.',
        '[4] CNX Software. Pine64 StarPro64 is a RISC-V SBC with ESWIN EIC7700X AI SoC, 32GB LPDDR5[EB/OL]. (2025-04-23). https://www.cnx-software.com/2025/04/23/pine64-starpro64-risc-v-sbc-eswin-eic7700x-ai-soc-32-gb-lpddr5/.',
        '[5] CNX Software. Canonical and ESWIN announces EBC77 RISC-V SBC with Ubuntu 24.04 support[EB/OL]. (2025-07-16). https://www.cnx-software.com/2025/07/16/canonical-and-eswin-announces-ebc77-risc-v-sbc-with-ubuntu-24-04-support/.',
        '[6] 全志科技. A733 产品页面[EB/OL]. https://www.allwinnertech.com/index.php?c=product&a=index&id=139&solveid=35.',
        '[7] 北京奕斯伟计算技术股份有限公司. EIC7700X Product Brief[EB/OL]. (2024-06-19). https://www.eswincomputing.com/.',
        '[8] SiFive. HiFive Premier P550[EB/OL]. https://www.sifive.com/boards/hifive-premier-p550.',
        '[9] Imagination Technologies. ESWIN Computing Pairs SiFive CPU, Imagination GPU and In House NPU in Latest RISC-V Edge Computing SoC[EB/OL]. https://www.imaginationtech.com/news/eswin-computing-pairs-sifive-cpu-and-imagination-gpu/.',
        '[10] IT之家. 首款基于全志 A733 处理器的单板计算机 Cubie A7A 发布，199 元起[EB/OL]. (2025). https://www.ithome.com/0/876/236.htm.',
        '[11] U-Boot 邮件列表. [PATCH 00/11] sunxi: Add support for A733 SoC[EB/OL]. (2025-11). https://lists.u-boot-project.org/pipermail/u-boot/2025-November/603430.html.',
        '[12] 芯智讯. 阿里玄铁 C930 深度解析：主频突破 3.4GHz，SPECint2006 得分 15.2/GHz[EB/OL]. (2025). https://www.icsmart.cn/94270/.',
        '[13] 新华网. 玄铁首款服务器级 CPU 本月开启交付，加快布局“高性能+AI”RISC-V 全链路[EB/OL]. (2025-02-28). http://www.news.cn/tech/20250228/f4fd7f4a23744e4f9763ed156429cd6c/c.html.',
        '[14] Milk-V. Megrez 开发板文档[EB/OL]. https://milkv.io/zh/docs/megrez/overview.',
        '[15] ArmSoM. Sige6 产品简介[EB/OL]. https://docs.armsom.com/armsom-sige6.',
    ]
    for r in refs:
        add_ref(doc, r)

    out = r'D:\Document\University\Embedded Computing Technology\homework2\ARM与RISC-V嵌入式处理器比较分析读书报告.docx'
    doc.save(out)
    print('已生成：', out)

if __name__ == '__main__':
    main()
