# 一. 下载 PX4 源码

```bash
git clone https://github.com/PX4/PX4-Autopilot.git --recursive
# 或特定版本浅克隆
git clone -b v1.15.0 --depth 1 --shallow-submodules https://github.com/PX4/PX4-Autopilot.git --recursive
```

若子模块下载失败，执行以下命令：

```bash
git submodule update --init --recursive
```

# 二. 环境配置

执行脚本：

```bash
cd /PX4-Autopilot/Tools/setup
bash ubuntu.sh
```

然后进行编译，以无仿真器模式启动 PX4 SITL：

```bash
cd ~/PX4-Autopilot
make px4_sitl_default none_iris
```

# 三. ROS 安装与环境配置
推荐鱼香 ROS 一键安装脚本，推荐安装完整桌面版 `*-desktop-full`：
```bash
wget http://fishros.com/install -O fishros && . Fishros
```

然后需配置 `~/.bashrc` 文件，打开该文件，在底部添加如下内容，保存

```bash
nano ~/.bashrc
# 写入：
# >>> PX4 initialize >>>
source ~/PX4-Autopilot/Tools/simulation/gazebo-classic/setup_gazebo.bash ~/PX4-Autopilot ~/PX4-Autopilot/build/px4_sitl_default
export ROS_PACKAGE_PATH=$ROS_PACKAGE_PATH:~/PX4-Autopilot
export ROS_PACKAGE_PATH=$ROS_PACKAGE_PATH:~/PX4-Autopilot/Tools/simulation/gazebo-classic/sitl_gazebo-classic
```
以上会把 PX4 仓库和编译的 Gazebo_PX4 插件加入 ROS 包搜寻的环境变量。

编译，以 gazebo-classic 仿真器模式启动 PX4 SITL，因为 ROS 安装包含 gazebo-classic：

```bash
cd ~/PX4-Autopilot
make px4_sitl_default gazebo
```

# 三. MAVROS 安装

```bash
sudo apt install \
    ros-noetic-mavros \
    ros-noetic-mavros-extras \
    ros-noetic-mavros-msgs

# 安装 GeographicLib 库
wget https://gitee.com/robin_shaun/XTDrone/raw/master/sitl_config/mavros/install_geographiclib_datasets.sh
sudo chmod +x ./install_geographiclib_datasets.sh
sudo ./install_geographiclib_datasets.sh

# 检查 MAVROS 是否安装成功可输入如下命令：
roslaunch px4 mavros_posix_sitl.launch

# 新打开一个终端，输入：
rostopic echo mavros/state
```
查看 MAVROS 和 PX4 连接情况。

# 四. 编写 ROS 应用程序节点
## 使用示例仓库：
```bash
mkdir ~/catkin_ws/src && cd ~/catkin_ws/src
git clone https://gitee.com/galaxylin/px4_sim_exp_2026.git

mv px4_sim_exp_2026/offboard_traj ./
rm -r px4_sim_exp_2026
```

## 手动创建流程：

创建 ROS 包

```bash
mkdir ~/catkin_ws/src && cd ~/catkin_ws/src
catkin_create_pkg offboard_traj roscpp std_msgs geometry_msgs mavros_msgs
```

编写 `CMakeLists.txt`，路径：`~/catkin_ws/src/offboard_traj/CMakeLists.txt`

```cmake
cmake_minimum_required(VERSION 3.0.2)
project(offboard_traj)

find_package(catkin REQUIRED COMPONENTS
  roscpp
  std_msgs
  geometry_msgs
  mavros_msgs
)

catkin_package(
  CATKIN_DEPENDS roscpp std_msgs geometry_msgs mavros_msgs
)

include_directories(
  ${catkin_INCLUDE_DIRS}
)

add_executable(traj_node src/main_node.cpp)
target_link_libraries(traj_node ${catkin_LIBRARIES})
add_dependencies(traj_node ${${PROJECT_NAME}_EXPORTED_TARGETS} ${catkin_EXPORTED_TARGETS})

add_compile_options(-std=c++14)
```

编写 C++ 源码，路径：`~/catkin_ws/src/offboard_traj/src/main_node.cpp`

```cpp
#include <ros/ros.h>
#include <geometry_msgs/PoseStamped.h>
#include <mavros_msgs/CommandBool.h>
#include <mavros_msgs/SetMode.h>
#include <mavros_msgs/State.h>

#include <cmath>
#include <vector>

mavros_msgs::State current_state;

void state_cb(const mavros_msgs::State::ConstPtr& msg)
{
    current_state = *msg;
}

//   x = a * sin(t)
//   y = (a/2) * sin(2t)
std::vector<geometry_msgs::PoseStamped> generateTraj(double amplitude,
                                                        double altitude,
                                                        int num_points)
{
    std::vector<geometry_msgs::PoseStamped> waypoints;
    waypoints.reserve(num_points);

    for (int i = 0; i < num_points; ++i) {
        double t = 2.0 * M_PI * static_cast<double>(i) / num_points;

        geometry_msgs::PoseStamped pose;
        pose.pose.position.x = amplitude * std::sin(t);
        pose.pose.position.y = (amplitude / 2.0) * std::sin(2.0 * t);
        pose.pose.position.z = altitude;
        pose.pose.orientation.w = 1.0;   // 保持水平朝向

        waypoints.push_back(pose);
    }
    return waypoints;
}

int main(int argc, char** argv)
{
    ros::init(argc, argv, "offboard_node");
    ros::NodeHandle nh;

    ros::Subscriber state_sub =
        nh.subscribe<mavros_msgs::State>("mavros/state", 10, state_cb);

    ros::Publisher local_pos_pub =
        nh.advertise<geometry_msgs::PoseStamped>(
            "mavros/setpoint_position/local", 10);

    ros::ServiceClient arming_client =
        nh.serviceClient<mavros_msgs::CommandBool>("mavros/cmd/arming");
    ros::ServiceClient set_mode_client =
        nh.serviceClient<mavros_msgs::SetMode>("mavros/set_mode");

    ros::Rate rate(20.0);

    // 等待 MAVROS 与飞控建立连接
    while (ros::ok() && !current_state.connected) {
        ros::spinOnce();
        rate.sleep();
    }

    // 起飞目标点：原地升至 2.5m
    geometry_msgs::PoseStamped takeoff_pose;
    takeoff_pose.pose.position.x = 0.0;
    takeoff_pose.pose.position.y = 0.0;
    takeoff_pose.pose.position.z = 2.5;
    takeoff_pose.pose.orientation.w = 1.0;

    // 切换 Offboard 前必须持续发送设定点
    for (int i = 0; i < 100 && ros::ok(); ++i) {
        local_pos_pub.publish(takeoff_pose);
        ros::spinOnce();
        rate.sleep();
    }

    mavros_msgs::SetMode offb_set_mode;
    offb_set_mode.request.custom_mode = "OFFBOARD";

    mavros_msgs::CommandBool arm_cmd;
    arm_cmd.request.value = true;

    ros::Time last_request = ros::Time::now();

    // 进入 Offboard 并解锁
    while (ros::ok() && !current_state.armed) {
        if (current_state.mode != "OFFBOARD" &&
            (ros::Time::now() - last_request > ros::Duration(5.0))) {
            if (set_mode_client.call(offb_set_mode) &&
                offb_set_mode.response.mode_sent) {
                ROS_INFO("OFFBOARD enabled");
            }
            last_request = ros::Time::now();
        } else {
            if (!current_state.armed &&
                (ros::Time::now() - last_request > ros::Duration(5.0))) {
                if (arming_client.call(arm_cmd) &&
                    arm_cmd.response.success) {
                    ROS_INFO("Vehicle armed");
                }
                last_request = ros::Time::now();
            }
        }
        local_pos_pub.publish(takeoff_pose);
        ros::spinOnce();
        rate.sleep();
    }

    // 给起飞爬升留出时间
    ROS_INFO("Climbing to takeoff altitude...");
    for (int i = 0; i < 100 && ros::ok(); ++i) {
        local_pos_pub.publish(takeoff_pose);
        ros::spinOnce();
        rate.sleep();
    }

    auto waypoints = generateTraj(4.0, 5.0, 24);    // 生成并追踪离散 8 字航点
    ROS_INFO("Tracking trajectory with %zu waypoints", waypoints.size());

    for (size_t i = 0; i < waypoints.size() && ros::ok(); ++i) {
        const auto& wp = waypoints[i];
        ROS_INFO("WP %zu/%zu: (%.2f, %.2f, %.2f)",
                 i + 1, waypoints.size(),
                 wp.pose.position.x,
                 wp.pose.position.y,
                 wp.pose.position.z);

        // 每个航点保持 40 个控制周期（20Hz × 2s），等待位置收敛
        for (int k = 0; k < 40 && ros::ok(); ++k) {
            local_pos_pub.publish(wp);
            ros::spinOnce();
            rate.sleep();
        }
    }

    ROS_INFO("Complete. Returning to home position...");

    // 返航点：起飞点 (0,0) 正上方
    geometry_msgs::PoseStamped home_pose;
    home_pose.pose.position.x = -3.0;
    home_pose.pose.position.y = 0.0;
    home_pose.pose.position.z = 5.0;   // 需与航线高度保持一致
    home_pose.pose.orientation.w = 1.0;

    // 飞回原点上方，保持约 5 秒让位置收敛
    ROS_INFO("Flying back to home above takeoff point...");
    for (int i = 0; i < 100 && ros::ok(); ++i) {   // 20Hz × 5s
        local_pos_pub.publish(home_pose);
        ros::spinOnce();
        rate.sleep();
    }

    // 切换到 AUTO.LAND 模式，让 PX4 自动垂直降落并上锁
    ROS_INFO("Switching to AUTO.LAND for landing...");
    mavros_msgs::SetMode land_set_mode;
    land_set_mode.request.custom_mode = "AUTO.LAND";

    if (set_mode_client.call(land_set_mode) && land_set_mode.response.mode_sent) {
        ROS_INFO("AUTO.LAND enabled");
    } else {
        ROS_WARN("Failed to switch to AUTO.LAND");
    }

    // 等待降落完成（armed 变为 false 表示已触地上锁）
    ros::Time land_start = ros::Time::now();
    while (ros::ok() && current_state.armed) {
        ros::spinOnce();
        rate.sleep();

        // 超时保护：60 秒仍未上锁则打印警告并退出等待
        if ((ros::Time::now() - land_start) > ros::Duration(60.0)) {
            ROS_WARN("Landing timeout, vehicle still armed. Check Gazebo/PX4 state.");
            break;
        }
    }

    if (!current_state.armed) {
        ROS_INFO("Landed and disarmed. Mission complete.");
    }

    return 0;
}
```

最后工作空间目录结构如下：
```bash
~/catkin_ws> tree
.
└── src
    ├── CMakeLists.txt -> /opt/ros/noetic/share/catkin/cmake/toplevel.cmake
    └── offboard_traj
        ├── CMakeLists.txt
        ├── package.xml
        ├── rviz
        │   └── traj_record.rviz
        └── src
            └── main_node.cpp

4 directories, 5 files
```

编译

```bash
cd ~/catkin_ws
catkin_make
source devel/setup.bash
```

# 运行测试
运行，分别开 4 个终端  

## 1.启动带 warehouse 世界的 PX4 SITL  

```bash
cd ~/PX4-Autopilot
roslaunch px4 posix_sitl.launch y:=1.5 z:=3.0 \
    world:=$HOME/PX4-Autopilot/Tools/simulation/gazebo-classic/sitl_gazebo-classic/worlds/warehouse.world
```

## 2. 启动MAVROS  

```bash
source /opt/ros/noetic/setup.bash
roslaunch mavros px4.launch fcu_url:="udp://:14540@127.0.0.1:14557"
```

## 3. 运行应用节点  

```bash
source /opt/ros/noetic/setup.bash
source ~/catkin_ws/devel/setup.bash
rosrun offboard_traj traj_node
```

## 4. 运行 rviz 显示航迹

```bash
rviz -d ~/catkin_ws/src/offboard_traj/rviz/traj_record.rviz
```

# 参考文章：

1. [Gazebo Classic Simulation](https://docs.px4.io/main/zh/sim_gazebo_classic/)
2. [Linux系统ubuntu20.04 无人机PX4 开发环境搭建](https://www.cnblogs.com/zhengyan6/p/18772480)
3. [ROS+Gazebo+PX4仿真步骤](https://blog.csdn.net/qq_19469271/article/details/119963938)
