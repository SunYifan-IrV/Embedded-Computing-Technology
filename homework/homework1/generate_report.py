# -*- coding: utf-8 -*-
"""生成课程报告 Word 文档：国产旋翼无人机对比分析"""
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn

EA = '宋体'
EA_HEI = '黑体'
ASCII = 'Times New Roman'

def set_run_font(run, size=12, ea=EA, ascii_font=ASCII, bold=False):
    run.font.name = ascii_font
    run.font.size = Pt(size)
    run.font.bold = bold
    rPr = run._element.get_or_add_rPr()
    rFonts = rPr.get_or_add_rFonts()
    rFonts.set(qn('w:ascii'), ascii_font)
    rFonts.set(qn('w:hAnsi'), ascii_font)
    rFonts.set(qn('w:eastAsia'), ea)

doc = Document()

# 默认样式：小四（12pt）、宋体、1.3 倍行距
normal = doc.styles['Normal']
normal.font.name = ASCII
normal.font.size = Pt(12)
normal.element.rPr.rFonts.set(qn('w:eastAsia'), EA)
normal.paragraph_format.line_spacing = 1.3
normal.paragraph_format.space_after = Pt(0)

def add_title(text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(6)
    r = p.add_run(text)
    set_run_font(r, size=16, ea=EA_HEI, bold=True)
    return p

def add_subtitle(text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(12)
    r = p.add_run(text)
    set_run_font(r, size=12, ea=EA_HEI, bold=False)
    return p

def add_h1(text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(6)
    r = p.add_run(text)
    set_run_font(r, size=14, ea=EA_HEI, bold=True)
    return p

def add_h2(text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(3)
    r = p.add_run(text)
    set_run_font(r, size=12, ea=EA_HEI, bold=True)
    return p

def add_body(text, indent=True):
    p = doc.add_paragraph()
    p.paragraph_format.line_spacing = 1.3
    if indent:
        p.paragraph_format.first_line_indent = Pt(24)
    r = p.add_run(text)
    set_run_font(r, size=12, ea=EA)
    return p

def add_kw(text):
    p = doc.add_paragraph()
    p.paragraph_format.line_spacing = 1.3
    p.paragraph_format.space_after = Pt(6)
    r = p.add_run(text)
    set_run_font(r, size=12, ea=EA, bold=True)
    return p

def add_ref(text):
    p = doc.add_paragraph()
    p.paragraph_format.line_spacing = 1.3
    p.paragraph_format.left_indent = Pt(21)
    p.paragraph_format.first_line_indent = Pt(-21)
    r = p.add_run(text)
    set_run_font(r, size=10.5, ea=EA)
    return p

def add_caption(text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(3)
    r = p.add_run(text)
    set_run_font(r, size=10.5, ea=EA_HEI, bold=True)
    return p

def add_table(header, rows, widths=None):
    t = doc.add_table(rows=1, cols=len(header))
    t.style = 'Table Grid'
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    hdr = t.rows[0].cells
    for i, h in enumerate(header):
        hdr[i].text = ''
        p = hdr[i].paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(h)
        set_run_font(r, size=9, ea=EA_HEI, bold=True)
    for row in rows:
        cells = t.add_row().cells
        for i, val in enumerate(row):
            cells[i].text = ''
            p = cells[i].paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT if i != 0 else WD_ALIGN_PARAGRAPH.CENTER
            r = p.add_run(val)
            set_run_font(r, size=9, ea=EA)
    if widths:
        for i, w in enumerate(widths):
            for row in t.rows:
                row.cells[i].width = Cm(w)
    return t

# ================= 标题 =================
add_title('国产旋翼无人机对比分析')
add_subtitle('——大疆经纬 Matrice 4T 与道通智能 EVO Max 4T（嵌入式系统·信息物理系统·物联网视角）')

# ================= 摘要 =================
add_h1('摘　要')
add_body('本文选取两家国内企业近期上市的行业级旋翼（多旋翼）无人机——深圳市大疆创新科技有限公司（下称“大疆”）2025 年 1 月发布的经纬 Matrice 4T（下称 M4T），与深圳市道通智能航空技术股份有限公司（下称“道通智能”）2023 年初发布、2024 年推出 V2 版本的 EVO Max 4T——作为对比对象，从嵌入式系统（处理器、操作系统、软件生态）、信息物理系统（CPS，感知—计算—控制闭环、实时性与可靠性）与物联网（IoT，云—边—端、通信组网与数据链路）三大视角切入，围绕处理器、操作系统、技术性能、软件生态、载荷能力、应用领域、知识产权、可靠性、安全性、易用性、能耗、价格共十二个维度展开系统对比。分析表明：大疆凭借全栈自研芯片、成熟的云平台与开发生态，在软硬件一体化、AI 能力、能效与生态成熟度上领先，是“标准化、平台化、规模化”路线的代表；道通智能则在宽温环境适应、720° 全向避障与无 GPS 飞行、A-Mesh 自组网与内置 4G、电池热插拔等方面形成差异化，是“灵活、鲁棒、开放”路线的代表。二者共同体现了国产无人机正从“会飞”向“算得动、连得上、信得过”的智能信息物理系统演进。')
add_kw('关键词：旋翼无人机；嵌入式系统；信息物理系统（CPS）；物联网（IoT）；大疆；道通智能')

# ================= 1 引言 =================
add_h1('1　引言')
add_body('多旋翼无人机是融合飞行控制、环境感知、无线通信与边缘计算的高集成度移动机器人，其本质是一个“能够飞行的信息物理系统（Cyber-Physical System, CPS）”，同时又是一个高度自主、可移动的“物联网（Internet of Things, IoT）传感器节点”。近年来，国产无人机已从早期以飞控稳定性为核心的阶段，全面迈入“算力上机、智能感知、云边协同、无人值守”的新阶段。在这一背景下，评价一款旋翼无人机的优劣，已不能只看飞行参数，而应同时考察其嵌入式软硬件平台、CPS 闭环质量与 IoT 连接能力。')
add_body('本文选取大疆 M4T 与道通智能 EVO Max 4T 作为对比对象，理由有三：其一，二者同属行业级四旋翼，同为“广角＋变焦＋红外＋激光测距”的多光融合载荷形态，产品定位高度重合，具备直接可比性；其二，二者分属国内无人机市场的第一梯队与主要挑战者，技术路线与生态策略差异显著，能充分展现嵌入式、CPS 与 IoT 的不同实现路径；其三，二者均处于当前在售主力机型的生命周期内，公开资料可获得性强。文章第三、四、五部分分别从嵌入式系统、信息物理系统与物联网视角展开机理层面的对比，第六部分给出十二维度的综合对照与评价，第七部分总结并展望。')

# ================= 2 公司与产品概况 =================
add_h1('2　公司与产品概况')
add_h2('2.1　大疆创新与经纬 Matrice 4T')
add_body('大疆创新 2006 年成立于深圳，是全球消费级与行业级无人机的绝对龙头，据多家市场研究机构估计，其全球民用无人机市场份额长期保持在七成上下。大疆的核心竞争力在于“飞控—云台—图传—相机—电池”全链路自研的垂直整合能力，以及围绕 DJI Pilot、FlightHub、Terra 构建的成熟软件生态。Matrice 4 系列于 2025 年 1 月发布，是接替 M30 系列的紧凑型行业平台，包含面向测绘的 M4D、面向巡检的 M4E 与面向多光融合的 M4T。M4T 主打“多光合一”，集成 4800 万像素广角、中长焦与长焦三支可见光相机、640×512 分辨率红外热成像相机、最远约 1800 米的激光测距仪，以及近红外（NIR）夜视补光灯，配合可选的 RTK 模块与 D-RTK 3 基站，构成一套“看得清、测得准、可夜视”的小型行业工具。')
add_h2('2.2　道通智能与 EVO Max 4T')
add_body('道通智能总部位于深圳，其技术积淀可追溯至汽车智能诊断设备厂商道通科技，2014 年前后切入无人机赛道，是国内少数能在行业级市场与大疆正面竞争的厂商。EVO Max 4T 于 2023 年初（CES 2023）发布，2024 年推出 V2 迭代版本，定位“自主飞行的多光融合行业平台”。其载荷为 8K 广角（4800 万像素、1/1.28 英寸传感器）、10 倍光学变焦（最大 160 倍混合变焦）、640×512 红外热成像与激光测距四合一，并主打 720° 全向避障、A-Mesh 自组网多机协同、内置 4G 通信、无 GPS 环境下视觉定位飞行与电池热插拔等差异化能力，强调在应急、能源巡检、公共安全等复杂场景下的鲁棒性。')

# ================= 3 嵌入式系统视角 =================
add_h1('3　嵌入式系统视角下的对比')
add_h2('3.1　处理器与计算架构')
add_body('嵌入式平台是无人机的“大脑”，决定其算力、能效与功能上限。大疆长期坚持“全栈自研”路线，其飞控主控、图传芯片与机载 AI 处理器均为自研或深度定制。官方虽未完全公开具体型号，但从公开拆解与行业资料看，其主控与图传采用自研专用集成电路（ASIC），并辅以用于视觉避障与 AI 识别的 NPU/GPU 加速单元，形成“专用算力＋通用算力”的异构架构。这种做法的优势在于软硬件协同设计可把算力、功耗与体积压到极致——这正是 M4T 能在约 1219 克的小机身内同时承载多路视频、全向避障与机载 AI 识别的关键；其代价则是封闭，第三方难以在芯片级二次开发。')
add_body('道通智能则更偏向“通用平台＋深度整合”路线：机载计算与图传采用成熟的商用 SoC 配合专用协处理器，智能遥控器明确基于 Android 系统，整体硬件形态更为开放。其优点是器件供应与迭代灵活、外设与协议兼容性好，便于集成第三方模块；代价是在同等功能下的集成度与单位功耗算力通常略逊于大疆的自研方案，这也部分解释了 EVO Max 4T 更重的整机（约 1600 克）与更短的标称续航。总体而言，两条路线并无绝对优劣，本质是“纵向一体化”与“横向开放集成”的权衡。')
add_h2('3.2　操作系统与软件栈')
add_body('无人机的软件体系通常分三层：飞控层、任务/视觉层、地面与云端。大疆 M4T 采用“实时操作系统（RTOS）＋Linux”的双系统架构：飞控侧运行自研实时内核，保证姿态解算与电机控制的确定性时延；视觉避障、AI 识别与任务调度运行在 Linux 侧，二者通过内部总线通信；地面端 DJI RC Plus 2 遥控器运行基于 Android 的定制系统，承载 DJI Pilot 2 应用；云端由 FlightHub 2 提供任务规划、设备与数据管理。道通 EVO Max 4T 的飞控同样运行自研实时固件，任务与视觉计算在机载 Linux 侧完成，地面端 Autel Smart Controller 运行 Android 系统与 Autel Enterprise 应用，云端由 SkyCommand Center 承担指挥调度。道通对外披露的嵌入式 OS 细节少于大疆，但其 Android 遥控器与相对开放的接口，使其更容易被第三方业务系统集成。')
add_h2('3.3　嵌入式软件生态')
add_body('软件生态是行业无人机“好不好用、能不能规模化”的决定性因素。大疆构建了目前行业最完整的开发生态：MSDK（移动端二次开发）、PSDK（负载扩展）、Cloud API（云端接入）与 UX SDK 等，覆盖从负载厂商到行业 ISV 的全链条，电力、安防、测绘等领域的成熟第三方应用数以百计，接口已成为事实上的行业标准。反观道通，虽也提供 SDK 与开放接口，但开发者规模、文档完善度与第三方应用数量与大疆仍有明显差距，生态“护城河”尚未形成。可以认为，软件生态是大疆相对道通最难以被短期追赶的壁垒，也是政企用户“用脚投票”的关键因素。')

# ================= 4 CPS 视角 =================
add_h1('4　信息物理系统（CPS）视角下的对比')
add_h2('4.1　感知—计算—控制的实时闭环')
add_body('从信息物理系统角度看，两款无人机都是典型的“感知—决策—执行”闭环系统：多类传感器（视觉、TOF/毫米波雷达、红外、激光、IMU/GNSS/RTK、气压计、磁力计）持续采集物理世界状态，机载计算单元在毫秒级周期内完成状态估计、融合与决策，驱动电调/电机与云台/载荷完成闭环，同时将遥测与视频回传。闭环的实时性与鲁棒性直接决定飞行安全。大疆 M4T 通过六向双目视觉与 TOF 实现全向避障，配合 RTK 与视觉定位可在无 GPS 的室内悬停，机载 AI 支持智能巡检、热斑与异常自动识别，感知—控制融合细腻、飞行动作平滑；道通 EVO Max 4T 则强调 720° 全向避障（视觉与雷达/TOF 融合），突出在强光、弱纹理、无 GPS 环境下通过视觉定位维持自主飞行，并针对抗电磁干扰做了专门设计。可以概括为：在“闭环的精细与顺滑”上大疆更优，在“恶劣环境下的鲁棒性”上道通的参数与工程取向更激进，二者对“可靠感知”的取舍不同。')
add_h2('4.2　实时性、可靠性与环境适应性')
add_body('可靠性既包括控制回路的确定性，也包括硬件的环境耐受与冗余设计。从参数看，M4T 防护等级 IP55、工作温度 -10℃～40℃；EVO Max 4T 防护等级 IP55、工作温度 -20℃～50℃，并支持电池热插拔与快速换电。可见道通在低温与宽温适应性上参数更优，适合北方严寒或高温作业场景；大疆的工作温度窗口相对保守，但其供应链与量产一致性更为成熟。二者都提供 IMU/指南针冗余与 RTK 定位，但大疆在飞控冗余与故障保护（如多传感器健康监测、异常自动处置）方面的工程积累更深。')
add_h2('4.3　安全性（飞行安全与数据安全）')
add_body('在 CPS 与 IoT 的交叉处，“安全”同时指向飞行安全与数据安全。大疆提供本地数据模式（Local Data Mode）、链路加密、飞行器—遥控器绑定、地理围栏（GEO）与遥控器身份验证，云侧 FlightHub 2 支持分级权限与操作审计，“断网可本地运行”的能力对政企合规尤为重要。道通同样提供数据加密与 SkyCommand 多级权限管理。整体上，大疆的安全合规体系更透明、更完整，道通在公开审计与第三方安全评估的透明度上仍有提升空间。此外，二者共有的图传/4G 链路被窃听或干扰的风险，是行业普遍待解的课题。')

# ================= 5 IoT 视角 =================
add_h1('5　物联网（IoT）视角下的对比')
add_h2('5.1　云—边—端协同架构')
add_body('无人机作为 IoT 中的移动节点，其价值高度依赖云—边—端协同。大疆已形成“端（无人机＋负载）—边（遥控器/地面站＋DJI Dock 3 机场）—云（FlightHub 2）”的完整闭环，尤其是 Dock 3 与 M4D/4TD 组成的“无人值守机场”方案，支持远程部署、自动充电、自动起降与定时巡检，是无人机 IoT 化与无人化的标杆。道通以 SkyCommand Center 为云端，配合 A-Mesh 多机自组网与热插拔换电，强调多机集群协同与应急场景下的快速响应，其“空地一体”解决方案同样在向无人值守演进。')
add_h2('5.2　通信与组网')
add_body('图传与组网能力决定无人机的“连接半径”。大疆采用 O4 Enterprise 图传，2.4/5.8 GHz 双频自动切换，最远约 25 公里，并可叠加 4G 增强；道通采用 Skylink 3.0 图传，最远约 20 公里，且内置 4G 模块、支持 A-Mesh 自组网实现多机中继与协同。单纯看标称图传距离，大疆占优；但道通在“多机自组网、弱信号中继”方面的原生能力更突出。二者在连接策略上分别偏向“单机强链路”与“组网强协同”。')
add_h2('5.3　数据闭环与能耗')
add_body('数据层面，二者均将遥测、视频流与载荷数据回传云端，形成“采集—回传—分析—决策”的数据闭环；能耗层面，M4T 标称续航约 49 分钟、整机约 1219 克，EVO Max 4T 约 42 分钟、约 1600 克。以“续航/整机重量”衡量能效，大疆明显占优，这与其自研芯片与动力系统一体化优化密切相关；道通则通过更大容量电池加热插拔换电，以“补能效率”弥补单次续航的不足。对连续作业场景，道通的换电策略甚至可能带来更高的有效作业时长。')

# ================= 6 十二维度综合对比 =================
add_h1('6　十二维度综合对比')

add_caption('表 1　两款无人机基本规格对比')
add_table(
    ['对比项目', '大疆 Matrice 4T', '道通 EVO Max 4T'],
    [
        ['发布时间', '2025 年 1 月', '2023 年 1 月（2024 推出 V2）'],
        ['整机重量', '约 1219 g', '约 1600 g'],
        ['标称续航', '约 49 min', '约 42 min'],
        ['图传/距离', 'O4 Enterprise，约 25 km', 'Skylink 3.0，约 20 km'],
        ['可见光相机', '48MP 广角＋中长焦＋长焦（7×光学/56×混合）', '8K 广角＋10×光学（160×混合）'],
        ['红外相机', '640×512，30 Hz', '640×512，30 Hz'],
        ['激光测距', '约 1800 m', '约 1200 m'],
        ['避障', '六向全向避障', '720° 全向避障'],
        ['防护/温度', 'IP55，-10～40℃', 'IP55，-20～50℃'],
        ['定位', 'GNSS＋RTK（可选）', 'GNSS＋RTK＋视觉定位'],
        ['云平台', 'DJI FlightHub 2', 'Autel SkyCommand Center'],
        ['特色能力', 'NIR 夜视、智能巡检 AI、兼容 Dock 3', 'A-Mesh 组网、内置 4G、电池热插拔'],
    ],
    widths=[3.2, 5.4, 5.4],
)

add_caption('表 2　十二维度综合对比')
add_table(
    ['维度', '大疆 Matrice 4T', '道通 EVO Max 4T', '简要评述'],
    [
        ['处理器与算力', '全栈自研 SoC＋NPU，软硬一体', '通用 SoC＋协处理，遥控端 Android', '大疆集成度/能效优，道通更开放'],
        ['操作系统', '自研 RTOS＋Linux 双系统', '自研飞控固件＋Android 遥控', '大疆自研程度更深'],
        ['技术性能', '续航约 49 min、图传约 25 km', '续航约 42 min、图传约 20 km', '单机参数大疆占优，道通宽温更强'],
        ['软件生态', 'Pilot 2/Flighthub 2/Terra＋MSDK/PSDK/Cloud API', 'Enterprise/Mission/SkyCommand＋SDK', '大疆生态成熟度显著领先'],
        ['载荷能力', '多光＋1800 m 激光测距＋NIR 夜视', '8K＋10×变焦＋红外＋激光测距', '各有侧重，均支持外挂负载'],
        ['应用领域', '电力/安防/消防/应急/测绘', '应急/能源/安防/测绘/集群', '高度重叠，道通偏应急与集群'],
        ['知识产权', '全球专利储备领先', '聚焦避障/图传/红外', '大疆数量与布局占优'],
        ['可靠性', 'IP55、-10～40℃', 'IP55、-20～50℃、热插拔', '道通宽温与换电更优'],
        ['安全性', '本地数据模式/加密/地理围栏', '加密/多级权限', '大疆合规体系更完善'],
        ['易用性', '开箱即用、App 成熟', '上手友好、自动化巡检', '大疆略优'],
        ['能耗', '续航/重量比更优', '单次续航短、靠换电', '大疆能效更优'],
        ['价格', '约 4～5 万元级（套装）', '约 5～8 万元级（套装）', '大疆性价比更高'],
    ],
    widths=[2.6, 4.4, 4.4, 3.4],
)

add_h2('6.1　分项评述')
add_body('处理器与操作系统方面，大疆凭借自研 SoC 与“RTOS＋Linux”双系统实现了更高的集成度与能效，道通则依托通用平台与 Android 遥控器获得更好的开放性与集成便利性。技术性能方面，大疆在续航、图传距离与整机轻量化上占优；道通在工作温度区间（-20～50℃）上更宽，环境适应面更广。软件生态方面，大疆的 MSDK/PSDK/Cloud API 与海量第三方应用构成显著的先发壁垒，道通生态仍处于追赶阶段。')
add_body('载荷能力方面，M4T 的“多光＋激光测距＋NIR 夜视”偏重“看的全、测的准”，EVO Max 4T 的 8K 广角与 160 倍混合变焦偏重“拍的清、拉得近”，二者均支持喊话器、探照灯、投掷等外挂负载。应用领域方面，二者在电力巡检、安防、消防应急、测绘上高度重叠，道通凭借 A-Mesh 组网与宽温能力在应急与集群协同场景更具特色。')
add_body('知识产权方面，大疆全球专利储备在数量与布局广度上领先，覆盖飞控、云台、图传、避障与电池管理等核心环节；道通智能亦积累了大量专利，集中于避障、图传与红外技术，二者之间及与国际厂商间亦存在专利诉讼历史。可靠性上二者同为 IP55，道通宽温与热插拔换电更优；安全性上大疆的本地数据模式、地理围栏与云侧审计体系更完善，更契合政企合规要求。易用性上大疆的开箱即用体验与成熟 App 略胜一筹；能耗上大疆以更高的续航/重量比占优；价格上大疆 M4T 套装约 4～5 万元级，道通 EVO Max 4T 约 5～8 万元级（海外约 1 万美元级），大疆性价比更高。需说明的是，上述价格均为参考价，实际随套装配置、保险与渠道浮动。')
add_h2('6.2　综合观点')
add_body('综合来看，大疆 M4T 胜在“体系力”：全栈自研的嵌入式平台、成熟的软件与云生态、极致的能效与易用性，使其成为“标准化、规模化、平台化”的代表，更适合作为企业级 IoT 节点进行大规模、无人值守化部署；道通 EVO Max 4T 胜在“差异化”：宽温环境适应、720° 避障与无 GPS 飞行、A-Mesh 组网与 4G 原生支持、热插拔换电，在应急、复杂电磁与恶劣环境下具有独特价值，是“灵活、鲁棒、开放”的代表。选择哪一款，本质上取决于用户是追求“平台与生态的红利”，还是“特定场景的鲁棒与灵活”。')

# ================= 7 结论与展望 =================
add_h1('7　结论与展望')
add_body('本文从嵌入式系统、信息物理系统与物联网三大视角，对国产两款近期上市的行业级旋翼无人机大疆 M4T 与道通 EVO Max 4T 进行了十二维度对比。结论是：大疆在自研芯片、软件生态、能效、安全合规与易用性上领先，代表平台化路线；道通在宽温环境、全向避障与无 GPS 飞行、自组网与换电灵活性上形成差异化，代表鲁棒开放路线。二者各有明确的市场定位与技术合理性。')
add_body('展望未来，从嵌入式系统看，AI 算力上机与“端侧智能模型”将成趋势，无人机的边缘计算能力将进一步提升；从信息物理系统看，异构冗余、形式化验证与安全认证有望成为行业标配，飞行安全与网络安全将走向融合治理；从物联网看，在低空经济政策驱动下，无人机将深度融入城市治理、能源巡检与应急体系，成为“机场＋云＋端”的无人化网络中高密度、可调度的移动节点。国产无人机之间的竞争，也将从“单机参数”之争，全面转向“平台＋生态＋数据”的体系之争。')

# ================= 8 参考资料 =================
add_h1('8　参考资料')
refs = [
    '[1] 大疆创新. 经纬 Matrice 4 系列产品介绍[EB/OL]. https://enterprise.dji.com/cn/matrice-4-series .',
    '[2] 大疆创新. DJI FlightHub 2 云端管理平台[EB/OL]. https://enterprise.dji.com/cn/flighthub-2 .',
    '[3] 道通智能. EVO Max 4T 产品页[EB/OL]. https://www.autelrobotics.com/productdetail/evo-max-4t/ .',
    '[4] 道通智能. 道通智能发布自主飞行无人机 EVO Max 4T[EB/OL]. https://www.autelrobotics.cn/news/796/ .',
    '[5] 道通智能. 集群智慧，数字未来——EVO Max 系列无人机及空地一体解决方案正式发布[EB/OL]. https://www.autelrobotics.cn/news/850/ .',
    '[6] IT之家. 道通智能发布自主飞行无人机 EVO Max 4T：集成广角、变焦、红外、激光测距，720° 全向避障[EB/OL]. https://www.ithome.com/0/666/470.htm .',
    '[7] 百度百科. DJI Matrice 4T 词条[EB/OL]. https://baike.baidu.com/item/DJI%20Matrice%204T/65292752 .',
    '[8] Heliguy. DJI M4TD vs M4T vs M30T 对比[EB/OL]. https://www.heliguy.com/blogs/posts/dji-m4td-vs-m4t-vs-m30t/ .',
    '[9] DSLRPros. DJI Matrice 4T vs 4TD: Key Differences, Dock 3 & Which to Choose[EB/OL]. https://www.dslrpros.com/blogs/enterprise-drones/dji-matrice-4-thermal-vs-4td .',
    '[10] DroneWuKong. Autel EVO Max 4T 平台资料（drone-integration-handbook）[EB/OL]. https://github.com/DroneWuKong/drone-integration-handbook/blob/main/platforms/cots/autel-evo-max-4t.md .',
]
for r in refs:
    add_ref(r)

out = r'D:\Document\University\Embedded Computing Technology\国产旋翼无人机对比分析报告.docx'
doc.save(out)
print('SAVED:', out)
