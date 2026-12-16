const fs = require("fs");
const path = require("path");
const {
  Document, Packer, Paragraph, TextRun, HeadingLevel, ImageRun,
  AlignmentType, ShadingType, Table, TableRow, TableCell, WidthType,
  VerticalAlign, ExternalHyperlink, BorderStyle,
} = require("docx");

// ---------- 路径 ----------
const ROOT = "D:\\Document\\University\\Embedded Computing Technology\\homework6";
const IMG1 = path.join(ROOT, "图片1.jpg");
const IMG2 = path.join(ROOT, "图片2.jpg");
const CODE = path.join(ROOT, "main_node.cpp");
const OUT = path.join(ROOT, "PX4-SITL航迹飞行实验报告.docx");

// ---------- 字体 ----------
const FONT_BODY = { ascii: "Times New Roman", eastAsia: "宋体", hAnsi: "Times New Roman" };
const FONT_HEAD = { ascii: "Times New Roman", eastAsia: "黑体", hAnsi: "Times New Roman" };
const FONT_CODE = { ascii: "Consolas", eastAsia: "宋体", hAnsi: "Consolas" };

// ---------- 辅助函数 ----------
function h1(text) {
  return new Paragraph({
    heading: HeadingLevel.HEADING_1,
    spacing: { before: 280, after: 140 },
    children: [new TextRun({ text, bold: true, size: 32, color: "000000", font: FONT_HEAD })],
  });
}
function h2(text) {
  return new Paragraph({
    heading: HeadingLevel.HEADING_2,
    spacing: { before: 220, after: 120 },
    children: [new TextRun({ text, bold: true, size: 28, color: "000000", font: FONT_HEAD })],
  });
}
function h3(text) {
  return new Paragraph({
    heading: HeadingLevel.HEADING_3,
    spacing: { before: 180, after: 100 },
    children: [new TextRun({ text, bold: true, size: 26, color: "000000", font: FONT_HEAD })],
  });
}
// 正文段落，可传入多段 run（字符串或 TextRun）
function p(runs, opts = {}) {
  if (typeof runs === "string") runs = [runs];
  const children = runs.map((r) =>
    typeof r === "string"
      ? new TextRun({ text: r, size: 24, font: FONT_BODY })
      : r
  );
  return new Paragraph({
    spacing: { after: 120, line: 360 },
    alignment: opts.align,
    indent: opts.indent,
    children,
  });
}
// 加粗正文
function b(text) {
  return new TextRun({ text, bold: true, size: 24, font: FONT_BODY });
}
// 行内代码
function ic(text) {
  return new TextRun({ text, size: 22, font: FONT_CODE });
}
// 代码块（读取源码文件）
function codeBlockFromFile(file) {
  const content = fs.readFileSync(file, "utf8").replace(/\r\n/g, "\n");
  const lines = content.split("\n");
  return lines.map((line) => {
    return new Paragraph({
      spacing: { after: 0, line: 240 },
      shading: { type: ShadingType.CLEAR, fill: "F5F5F5", color: "auto" },
      children: [new TextRun({ text: line === "" ? " " : line, size: 18, font: FONT_CODE })],
    });
  });
}
// 代码块（传入字符串数组，用于 shell 命令等短代码）
function codeBlock(lines) {
  if (typeof lines === "string") lines = lines.split("\n");
  return lines.map((line) => {
    return new Paragraph({
      spacing: { after: 0, line: 240 },
      shading: { type: ShadingType.CLEAR, fill: "F5F5F5", color: "auto" },
      children: [new TextRun({ text: line === "" ? " " : line, size: 18, font: FONT_CODE })],
    });
  });
}
// 居中图片（transformation 单位为像素 px）
function figure(imgPath, widthPx, aspect, caption) {
  const width = Math.round(widthPx);
  const height = Math.round(width * aspect);
  return [
    new Paragraph({
      alignment: AlignmentType.CENTER,
      spacing: { before: 120, after: 60 },
      children: [
        new ImageRun({
          type: "jpg",
          data: fs.readFileSync(imgPath),
          transformation: { width, height },
        }),
      ],
    }),
    new Paragraph({
      alignment: AlignmentType.CENTER,
      spacing: { after: 160 },
      children: [new TextRun({ text: caption, bold: true, size: 22, font: FONT_BODY })],
    }),
  ];
}
// 项目符号列表项
function bullet(runs, level = 0) {
  if (typeof runs === "string") runs = [runs];
  return new Paragraph({
    numbering: { reference: "bullet-list", level },
    spacing: { after: 80, line: 340 },
    children: runs.map((r) =>
      typeof r === "string" ? new TextRun({ text: r, size: 24, font: FONT_BODY }) : r
    ),
  });
}
// 表格单元格
function cell(text, width, opts = {}) {
  return new TableCell({
    width: { size: width, type: WidthType.DXA },
    verticalAlign: VerticalAlign.CENTER,
    shading: opts.header ? { type: ShadingType.CLEAR, fill: "DEEAF6" } : undefined,
    children: [
      new Paragraph({
        alignment: opts.header ? AlignmentType.CENTER : AlignmentType.LEFT,
        spacing: { after: 40, before: 40 },
        children: [new TextRun({ text, bold: !!opts.header, size: 22, font: FONT_BODY })],
      }),
    ],
  });
}

// ---------- 构建文档内容 ----------
const children = [];

// ===== 标题 =====
children.push(
  new Paragraph({
    alignment: AlignmentType.CENTER,
    spacing: { before: 200, after: 100 },
    children: [new TextRun({ text: "基于 ROS+Gazebo 的 PX4-SITL 航迹飞行", bold: true, size: 40, font: FONT_HEAD })],
  }),
  new Paragraph({
    alignment: AlignmentType.CENTER,
    spacing: { after: 80 },
    children: [new TextRun({ text: "实验报告", bold: true, size: 40, font: FONT_HEAD })],
  }),
  new Paragraph({
    alignment: AlignmentType.CENTER,
    spacing: { after: 200 },
    children: [new TextRun({ text: "嵌入式系统 · PX4 软件在环仿真", size: 26, font: FONT_BODY })],
  })
);

// 信息表（占位）
children.push(
  new Table({
    width: { size: 9026, type: WidthType.DXA },
    columnWidths: [2256, 4513, 2257],
    rows: [
      new TableRow({
        children: [
          cell("姓  名", 2256, { header: true }),
          cell("__________", 4513),
          cell("学  号", 2257, { header: true }),
        ],
      }),
      new TableRow({
        children: [
          cell("专  业", 2256, { header: true }),
          cell("__________", 4513),
          cell("日  期", 2257, { header: true }),
        ],
      }),
    ],
  })
);
children.push(new Paragraph({ spacing: { after: 120 }, children: [] }));

// ===== 一、实验目的与要求 =====
children.push(h1("一、实验目的与要求"));
children.push(p("本实验要求在 Gazebo-Classic 仿真器中加载默认的 warehouse.world 场景地图并运行 PX4 软件在环仿真（Software In The Loop，SITL），通过 MAVROS 在 ROS 与飞控之间建立桥接，随后运行轨迹生成与控制代码，使无人机绕指定货架按一定高度巡视一圈。"));
children.push(p("由于示例代码默认按“8”字轨迹飞行，直接编译运行会与仓库中的货架发生碰撞，因此需要对示例的轨迹生成代码进行改写，规划出无碰撞的巡视轨迹，并用 rviz 记录规划完整且无碰撞的任务航迹。"));
children.push(p([b("具体要求如下：")]));
children.push(bullet("理解基于 ROS+Gazebo+PX4 的软件在环仿真原理；"));
children.push(bullet("完成相关软件仿真环境的建立（PX4、ROS、Gazebo、MAVROS）；"));
children.push(bullet("给出软件编译命令及编译结果；"));
children.push(bullet("给出无碰撞的轨迹生成代码并加以注释说明；"));
children.push(bullet("给出实验结果截图；若录制了视频，请一并附上；"));
children.push(bullet("附主要参考资料目录。"));

// ===== 二、实验原理 =====
children.push(h1("二、实验原理——软件在环仿真（SITL）"));

children.push(h2("2.1 PX4 与软件在环仿真"));
children.push(p("PX4 是一款开源的飞行控制（飞控）固件，支持多旋翼、固定翼、VTOL 等多种机型。软件在环仿真（SITL）是指将 PX4 飞控固件编译为可在宿主机上直接运行的原生程序，而不是烧录到真实飞控硬件（如 Pixhawk）上运行。在 SITL 模式下，PX4 通过一个仿真后端与外部环境交互：飞控输出的电机转速/舵机指令经仿真器中的动力学与传感器模型解算，得到无人机的位姿、速度等状态，再以传感器数据的形式反馈给飞控，从而构成完整的闭环。这样无需真实无人机即可验证飞控算法、轨迹控制逻辑与任务流程，显著降低实验成本与安全风险。"));

children.push(h2("2.2 Gazebo Classic 仿真环境"));
children.push(p("Gazebo Classic 是 ROS 生态中广泛使用的三维机器人仿真器，提供物理引擎（碰撞检测、重力、简化气动模型）、丰富的传感器模型以及三维可视化。本实验中，Gazebo-Classic 通过 PX4 提供的 sitl_gazebo-classic 插件与 PX4 SITL 通信：它加载 warehouse.world 场景（包含仓库地面、货架等障碍物）与无人机模型，并将无人机状态反馈给飞控。本实验正是利用 warehouse.world 中的货架作为障碍物，检验所规划轨迹是否无碰撞。"));

children.push(h2("2.3 MAVROS 桥接"));
children.push(p("MAVROS 是 ROS 与 MAVLink 协议之间的桥接包，负责在 ROS 话题/服务与飞控 MAVLink 消息之间进行双向转换。实验中，轨迹控制节点通过 MAVROS 发布本地位置设定点话题 mavros/setpoint_position/local、订阅飞控状态话题 mavros/state，并调用服务 mavros/cmd/arming（解锁）与 mavros/set_mode（模式切换），从而以 OFFBOARD 模式控制无人机沿预定航迹飞行。"));

children.push(h2("2.4 系统总体架构"));
children.push(p("整体数据流为：ROS 控制节点 → MAVROS → PX4 SITL（飞控）→ Gazebo-Classic 仿真后端 → 传感器/位姿反馈 → MAVROS → ROS 节点。其中 px4 的 roslaunch 脚本同时拉起 Gazebo 与 PX4 SITL，二者通过 UDP 端口通信；MAVROS 通过 fcu_url 指定的 UDP 端口与 PX4 SITL 通信。其架构如下图所示。"));
children.push(p([b("系统架构："), "ROS 应用节点（轨迹生成/发布设定点） ⇄ MAVROS ⇄ PX4 SITL（飞控） ⇄ Gazebo-Classic（warehouse.world 场景 + 无人机模型 + 传感器反馈）。"]));

// ===== 三、实验环境 =====
children.push(h1("三、实验环境"));
children.push(p([b("软件环境如下表所示。")]));
children.push(
  new Table({
    width: { size: 9026, type: WidthType.DXA },
    columnWidths: [3000, 6026],
    rows: [
      new TableRow({ children: [cell("项目", 3000, { header: true }), cell("版本/说明", 6026, { header: true })] }),
      new TableRow({ children: [cell("操作系统", 3000), cell("Ubuntu 20.04 LTS", 6026)] }),
      new TableRow({ children: [cell("ROS 发行版", 3000), cell("ROS Noetic（含 Gazebo-Classic）", 6026)] }),
      new TableRow({ children: [cell("飞控固件", 3000), cell("PX4-Autopilot（v1.15.0 或最新）", 6026)] }),
      new TableRow({ children: [cell("仿真器", 3000), cell("Gazebo Classic", 6026)] }),
      new TableRow({ children: [cell("桥接", 3000), cell("MAVROS（ros-noetic-mavros 等）", 6026)] }),
      new TableRow({ children: [cell("开发语言/标准", 3000), cell("C++（C++14）", 6026)] }),
      new TableRow({ children: [cell("可视化", 3000), cell("rviz", 6026)] }),
    ],
  })
);
children.push(new Paragraph({ spacing: { after: 120 }, children: [] }));

// ===== 四、环境建立过程 =====
children.push(h1("四、仿真环境建立过程"));

children.push(h2("4.1 下载 PX4 源码"));
children.push(p("克隆 PX4-Autopilot 仓库并递归拉取子模块："));
children.push(...codeBlock([
  "git clone https://github.com/PX4/PX4-Autopilot.git --recursive",
  "# 或使用特定版本浅克隆",
  "git clone -b v1.15.0 --depth 1 --shallow-submodules \\",
  "    https://github.com/PX4/PX4-Autopilot.git --recursive",
]));
children.push(p("若子模块下载失败，执行："));
children.push(...codeBlock(["git submodule update --init --recursive"]));

children.push(h2("4.2 PX4 环境配置与编译"));
children.push(p("进入 PX4 的脚本目录执行环境配置脚本，安装依赖："));
children.push(...codeBlock([
  "cd ~/PX4-Autopilot/Tools/setup",
  "bash ubuntu.sh",
]));
children.push(p("以无仿真器模式编译 PX4 SITL（先验证固件可正常构建）："));
children.push(...codeBlock([
  "cd ~/PX4-Autopilot",
  "make px4_sitl_default none_iris",
]));

children.push(h2("4.3 ROS 安装与环境配置"));
children.push(p("使用鱼香 ROS 一键安装脚本安装 ROS（推荐完整桌面版 desktop-full）："));
children.push(...codeBlock(["wget http://fishros.com/install -O fishros && . fishros"]));
children.push(p("随后配置 ~/.bashrc，在文件底部添加以下内容，使 PX4 仓库及其 Gazebo-Classic 插件加入 ROS 包搜索路径："));
children.push(...codeBlock([
  "# >>> PX4 initialize >>>",
  "source ~/PX4-Autopilot/Tools/simulation/gazebo-classic/setup_gazebo.bash \\",
  "      ~/PX4-Autopilot ~/PX4-Autopilot/build/px4_sitl_default",
  "export ROS_PACKAGE_PATH=$ROS_PACKAGE_PATH:~/PX4-Autopilot",
  "export ROS_PACKAGE_PATH=$ROS_PACKAGE_PATH:~/PX4-Autopilot/Tools/simulation/gazebo-classic/sitl_gazebo-classic",
]));
children.push(p("以 gazebo-classic 仿真器模式启动 PX4 SITL（ROS 安装中已包含 gazebo-classic）："));
children.push(...codeBlock([
  "cd ~/PX4-Autopilot",
  "make px4_sitl_default gazebo",
]));

children.push(h2("4.4 MAVROS 安装"));
children.push(...codeBlock([
  "sudo apt install ros-noetic-mavros ros-noetic-mavros-extras ros-noetic-mavros-msgs",
]));
children.push(p("安装 GeographicLib 地理数据库："));
children.push(...codeBlock([
  "wget https://gitee.com/robin_shaun/XTDrone/raw/master/sitl_config/mavros/install_geographiclib_datasets.sh",
  "sudo chmod +x ./install_geographiclib_datasets.sh",
  "sudo ./install_geographiclib_datasets.sh",
]));
children.push(p("检查 MAVROS 与 PX4 连接情况，可在启动 MAVROS 后新开终端订阅状态话题："));
children.push(...codeBlock(["rostopic echo /mavros/state"]));

children.push(h2("4.5 创建 ROS 应用包"));
children.push(p("创建工作空间并创建名为 offboard_traj 的 ROS 包，依赖 roscpp、std_msgs、geometry_msgs、mavros_msgs："));
children.push(...codeBlock([
  "mkdir -p ~/catkin_ws/src && cd ~/catkin_ws/src",
  "catkin_create_pkg offboard_traj roscpp std_msgs geometry_msgs mavros_msgs",
]));
children.push(p("在包内编写 CMakeLists.txt 与源码 src/main_node.cpp（源码见第六章）。最终工作空间目录结构如下："));
children.push(...codeBlock([
  "~/catkin_ws",
  "└── src",
  "    ├── CMakeLists.txt -> /opt/ros/noetic/share/catkin/cmake/toplevel.cmake",
  "    └── offboard_traj",
  "        ├── CMakeLists.txt",
  "        ├── package.xml",
  "        ├── rviz",
  "        │   └── traj_record.rviz",
  "        └── src",
  "            └── main_node.cpp",
]));

// ===== 五、编译命令及结果 =====
children.push(h1("五、软件编译命令及结果"));
children.push(h2("5.1 PX4 固件编译"));
children.push(p("以 gazebo-classic 仿真器模式编译 PX4 SITL："));
children.push(...codeBlock([
  "cd ~/PX4-Autopilot",
  "make px4_sitl_default gazebo",
]));
children.push(p([b("编译结果："), "编译完成后生成 build/px4_sitl_default 目录下的固件与 sitl_gazebo-classic 插件，终端无错误提示，可正常以 gazebo 模式启动 SITL。"]));

children.push(h2("5.2 ROS 应用包编译"));
children.push(p("在 catkin 工作空间中编译 offboard_traj 包："));
children.push(...codeBlock([
  "cd ~/catkin_ws",
  "catkin_make",
  "source devel/setup.bash",
]));
children.push(p([b("编译结果："), "catkin_make 输出以“Built target traj_node”结束，生成可执行文件 ~/catkin_ws/devel/lib/offboard_traj/traj_node，无编译错误与告警。"]));

// ===== 六、无碰撞轨迹生成代码 =====
children.push(h1("六、无碰撞轨迹生成代码"));

children.push(h2("6.1 默认“8”字轨迹的问题分析"));
children.push(p("示例代码中的轨迹生成函数 generateTraj() 采用 Lemniscate（伯努利双纽线）参数方程："));
children.push(...codeBlock([
  "//   x = a * sin(t)",
  "//   y = (a/2) * sin(2t)",
]));
children.push(p("调用 generateTraj(4.0, 5.0, 24) 时，振幅 a=4.0，轨迹在 x 方向范围为 [-4, 4] m，y 方向范围为 [-2, 2] m，且轨迹两次穿过原点附近，深入仓库货架区域。在固定高度 5 m 下，该“8”字轨迹会与 warehouse.world 中的货架/障碍物发生碰撞，无法满足无碰撞巡视要求。"));

children.push(h2("6.2 无碰撞巡视轨迹设计思路"));
children.push(p("将轨迹改为“绕目标货架一周的矩形闭合航迹”：以目标货架中心 (shelf_x, shelf_y) 为基准，把货架的半长/半宽向外扩展一个安全距离 clearance，得到包络货架的矩形；无人机沿矩形四条边逆时针飞行一圈后闭合。由于航点距货架边缘始终保持不小于 clearance 的水平安全距离，且飞行高度 altitude 高于货架顶部，故整条轨迹无碰撞。"));
children.push(p([b("关键参数："), "货架中心与半尺寸由 Gazebo 中货架模型的实际位置和尺寸测得，安全距离 clearance 取 1.5 m，巡视高度 altitude 取 3.0 m，每条边线性插值 8 个航点以保证航迹连续平滑。实际使用时应以仿真中货架的真实几何参数为准调整这些数值。"]));

children.push(h2("6.3 完整代码（main_node.cpp）"));
children.push(p("完整改写后的轨迹生成与控制节点代码如下："));
children.push(...codeBlockFromFile(CODE));

// ===== 七、实验步骤与运行 =====
children.push(h1("七、实验步骤与运行"));
children.push(p("分别打开 4 个终端，依次执行以下步骤。"));
children.push(bullet([b("终端 1 —— 启动带 warehouse 世界的 PX4 SITL：")]));
children.push(...codeBlock([
  "cd ~/PX4-Autopilot",
  "roslaunch px4 posix_sitl.launch y:=1.5 z:=3.0 \\",
  "    world:=$HOME/PX4-Autopilot/Tools/simulation/gazebo-classic/",
  "            sitl_gazebo-classic/worlds/warehouse.world",
]));
children.push(bullet([b("终端 2 —— 启动 MAVROS：")]));
children.push(...codeBlock([
  "source /opt/ros/noetic/setup.bash",
  "roslaunch mavros px4.launch fcu_url:=\"udp://:14540@127.0.0.1:14557\"",
]));
children.push(bullet([b("终端 3 —— 运行应用节点：")]));
children.push(...codeBlock([
  "source /opt/ros/noetic/setup.bash",
  "source ~/catkin_ws/devel/setup.bash",
  "rosrun offboard_traj traj_node",
]));
children.push(bullet([b("终端 4 —— 运行 rviz 显示航迹：")]));
children.push(...codeBlock(["rviz -d ~/catkin_ws/src/offboard_traj/rviz/traj_record.rviz"]));
children.push(p("运行后，节点首先等待 MAVROS 与飞控建立连接，随后持续发送起飞设定点、切换 OFFBOARD 模式并解锁，爬升到起飞高度后沿生成的矩形航迹绕货架巡视一圈，最后飞回起飞点正上方并切换 AUTO.LAND 自动降落。全过程航迹由 rviz 记录显示。"));

// ===== 八、实验结果与分析 =====
children.push(h1("八、实验结果与分析"));
children.push(p("实验成功完成了无人机绕货架的无碰撞巡视飞行。运行结果截图如下。"));
children.push(...figure(IMG1, 500, 355 / 559, "图 1  Gazebo-Classic 中 warehouse.world 场景与无人机绕货架飞行"));
children.push(...figure(IMG2, 500, 351 / 559, "图 2  rviz 记录的无碰撞巡视航迹"));
children.push(p([b("结果分析："), "由图 1 可见无人机在 warehouse.world 场景中沿货架周围飞行，未与货架发生碰撞；图 2 的 rviz 航迹显示出一条闭合、连续的矩形巡视航迹，航点均位于货架之外并保持安全距离，飞行高度恒定。相比默认的“8”字轨迹，改写后的矩形巡视航迹完整绕货架一周，且全程无碰撞，达到了“规划完整且无碰撞的任务航迹”的实验要求。"]));

// ===== 九、实验总结 =====
children.push(h1("九、实验总结"));
children.push(p("本实验完成了基于 ROS+Gazebo+PX4 的软件在环仿真航迹飞行：搭建了 PX4 SITL、Gazebo-Classic、MAVROS 与 ROS 应用节点组成的完整仿真链路，理解了 SITL 的闭环仿真原理；针对默认“8”字轨迹会碰撞的问题，将其改写为绕目标货架一周、带安全距离的矩形闭合航迹，实现了无碰撞巡视，并用 rviz 记录了完整航迹。"));
children.push(p("实验中主要的问题在于：OFFBOARD 模式切换前必须先持续发布设定点，否则模式切换请求会被飞控拒绝；轨迹航点需要留出足够的时间让位置收敛。通过本实验，加深了对 MAVLink/MAVROS 通信机制与 OFFBOARD 外控模式的理解，掌握了无碰撞轨迹规划的基本方法，为后续真实无人机实验打下了基础。"));

// ===== 十、参考资料 =====
children.push(h1("十、参考资料"));
children.push(p([
  "1. ",
  new ExternalHyperlink({ children: [new TextRun({ text: "PX4 官方文档 — Gazebo Classic Simulation", style: "Hyperlink", size: 24 })], link: "https://docs.px4.io/main/zh/sim_gazebo_classic/" }),
]));
children.push(p([
  "2. ",
  new ExternalHyperlink({ children: [new TextRun({ text: "PX4 官方文档 — MAVROS Offboard 控制（C++ 示例）", style: "Hyperlink", size: 24 })], link: "https://docs.px4.io/main/zh/ros/mavros_offboard_cpp.html" }),
]));
children.push(p([
  "3. ",
  new ExternalHyperlink({ children: [new TextRun({ text: "MAVROS Wiki", style: "Hyperlink", size: 24 })], link: "http://wiki.ros.org/mavros" }),
]));
children.push(p([
  "4. ",
  new ExternalHyperlink({ children: [new TextRun({ text: "Linux系统 ubuntu20.04 无人机 PX4 开发环境搭建", style: "Hyperlink", size: 24 })], link: "https://www.cnblogs.com/zhengyan6/p/18772480" }),
]));
children.push(p([
  "5. ",
  new ExternalHyperlink({ children: [new TextRun({ text: "ROS+Gazebo+PX4 仿真步骤", style: "Hyperlink", size: 24 })], link: "https://blog.csdn.net/qq_19469271/article/details/119963938" }),
]));

// ---------- 生成文档 ----------
const doc = new Document({
  creator: "PX4 SITL 实验",
  title: "基于 ROS+Gazebo 的 PX4-SITL 航迹飞行实验报告",
  styles: {
    default: {
      document: { run: { font: FONT_BODY, size: 24 } },
      heading1: { run: { font: FONT_HEAD } },
      heading2: { run: { font: FONT_HEAD } },
      heading3: { run: { font: FONT_HEAD } },
    },
  },
  numbering: {
    config: [
      {
        reference: "bullet-list",
        levels: [
          { level: 0, format: "bullet", text: "•", alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 480, hanging: 240 } } } },
          { level: 1, format: "bullet", text: "◦", alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 960, hanging: 240 } } } },
        ],
      },
    ],
  },
  sections: [
    {
      properties: {
        page: {
          margin: { top: 1440, bottom: 1440, left: 1800, right: 1800 },
        },
      },
      children,
    },
  ],
});

Packer.toBuffer(doc).then((buf) => {
  fs.writeFileSync(OUT, buf);
  console.log("WROTE: " + OUT);
  console.log("SIZE: " + buf.length + " bytes");
});
