// ============================================================================
//  main_node.cpp —— PX4 SITL 无碰撞巡视轨迹生成与控制节点
//
//  实验：基于 ROS+Gazebo 的 PX4-SITL 航迹飞行
//  功能：MAVROS 连接后，切换 OFFBOARD 模式并解锁，绕指定货架按固定高度
//        巡视一圈（矩形闭合航迹），随后切 AUTO.LAND 自动降落。
//
//  与默认示例的差异：默认 generateTraj() 生成 8 字（Lemniscate）轨迹，
//        其在仓库中会与货架/障碍物发生碰撞。本代码将其改写为
//        generatePatrolTraj()，生成绕货架一周、带安全距离的矩形航迹，
//        从而保证航点全部位于货架外，实现无碰撞巡视。
// ============================================================================

#include <ros/ros.h>
#include <geometry_msgs/PoseStamped.h>
#include <mavros_msgs/CommandBool.h>
#include <mavros_msgs/SetMode.h>
#include <mavros_msgs/State.h>

#include <cmath>
#include <vector>
#include <utility>

// 全局飞控状态
mavros_msgs::State current_state;

// 状态回调：订阅 mavros/state，更新当前连接、解锁、飞行模式等信息
void state_cb(const mavros_msgs::State::ConstPtr& msg)
{
    current_state = *msg;
}

// ----------------------------------------------------------------------------
// 生成绕货架一周的矩形巡视航迹（无碰撞）
//
// 原理：以目标货架中心 (shelf_x, shelf_y) 为基准，将货架的半长/半宽
//       向外扩展安全距离 clearance，得到包络货架的矩形；无人机沿该矩形
//       四条边逆时针飞行一圈。由于航点距货架边缘始终保持 clearance 的
//       水平安全距离，且飞行高度 altitude 高于货架顶部，故不会碰撞。
//
// 参数：
//   shelf_x, shelf_y : 货架中心在本地 ENU 坐标下的位置
//   shelf_hx, shelf_hy : 货架沿 x/y 方向的半长、半宽（由 Gazebo 模型测得）
//   clearance : 航迹相对货架外沿的水平安全距离
//   altitude  : 巡视高度（应高于货架顶部，或保证水平距离足够大）
//   points_per_edge : 每条边线性插值的航点数（越多越平滑）
// ----------------------------------------------------------------------------
std::vector<geometry_msgs::PoseStamped>
generatePatrolTraj(double shelf_x, double shelf_y,
                   double shelf_hx, double shelf_hy,
                   double clearance, double altitude,
                   int points_per_edge)
{
    // 巡视矩形半长/半宽 = 货架半尺寸 + 安全距离
    const double Lx = shelf_hx + clearance;
    const double Ly = shelf_hy + clearance;

    // 矩形四个顶点（逆时针），最后追加起点形成闭合回路
    const std::vector<std::pair<double, double>> corners = {
        {shelf_x - Lx, shelf_y - Ly},   // 顶点1：左下
        {shelf_x + Lx, shelf_y - Ly},   // 顶点2：右下
        {shelf_x + Lx, shelf_y + Ly},   // 顶点3：右上
        {shelf_x - Lx, shelf_y + Ly},   // 顶点4：左上
        {shelf_x - Lx, shelf_y - Ly}    // 回到顶点1，闭合
    };

    std::vector<geometry_msgs::PoseStamped> waypoints;
    waypoints.reserve(4 * points_per_edge + 1);

    // 对每条边做线性插值，生成离散航点
    for (size_t e = 0; e + 1 < corners.size(); ++e)
    {
        const double x0 = corners[e].first;
        const double y0 = corners[e].second;
        const double x1 = corners[e + 1].first;
        const double y1 = corners[e + 1].second;

        for (int k = 0; k < points_per_edge; ++k)
        {
            const double s = static_cast<double>(k) / points_per_edge;

            geometry_msgs::PoseStamped pose;
            pose.pose.position.x = x0 + (x1 - x0) * s;   // 边内线性插值
            pose.pose.position.y = y0 + (y1 - y0) * s;
            pose.pose.position.z = altitude;             // 固定巡视高度
            pose.pose.orientation.w = 1.0;               // 保持水平朝向

            waypoints.push_back(pose);
        }
    }

    return waypoints;
}

int main(int argc, char** argv)
{
    ros::init(argc, argv, "offboard_node");
    ros::NodeHandle nh;

    // 订阅飞控状态
    ros::Subscriber state_sub =
        nh.subscribe<mavros_msgs::State>("mavros/state", 10, state_cb);

    // 发布本地位置设定点
    ros::Publisher local_pos_pub =
        nh.advertise<geometry_msgs::PoseStamped>(
            "mavros/setpoint_position/local", 10);

    // 解锁 / 模式切换服务客户端
    ros::ServiceClient arming_client =
        nh.serviceClient<mavros_msgs::CommandBool>("mavros/cmd/arming");
    ros::ServiceClient set_mode_client =
        nh.serviceClient<mavros_msgs::SetMode>("mavros/set_mode");

    ros::Rate rate(20.0);   // 20Hz 控制周期

    // 等待 MAVROS 与飞控建立连接
    while (ros::ok() && !current_state.connected)
    {
        ros::spinOnce();
        rate.sleep();
    }

    // 起飞目标点：原地升至 2.5m
    geometry_msgs::PoseStamped takeoff_pose;
    takeoff_pose.pose.position.x = 0.0;
    takeoff_pose.pose.position.y = 0.0;
    takeoff_pose.pose.position.z = 2.5;
    takeoff_pose.pose.orientation.w = 1.0;

    // 切换 Offboard 前必须持续发送设定点，否则切模式请求会被拒绝
    for (int i = 0; i < 100 && ros::ok(); ++i)
    {
        local_pos_pub.publish(takeoff_pose);
        ros::spinOnce();
        rate.sleep();
    }

    mavros_msgs::SetMode offb_set_mode;
    offb_set_mode.request.custom_mode = "OFFBOARD";

    mavros_msgs::CommandBool arm_cmd;
    arm_cmd.request.value = true;

    ros::Time last_request = ros::Time::now();

    // 进入 OFFBOARD 并解锁（带 5s 请求间隔保护）
    while (ros::ok() && !current_state.armed)
    {
        if (current_state.mode != "OFFBOARD" &&
            (ros::Time::now() - last_request > ros::Duration(5.0)))
        {
            if (set_mode_client.call(offb_set_mode) &&
                offb_set_mode.response.mode_sent)
            {
                ROS_INFO("OFFBOARD enabled");
            }
            last_request = ros::Time::now();
        }
        else
        {
            if (!current_state.armed &&
                (ros::Time::now() - last_request > ros::Duration(5.0)))
            {
                if (arming_client.call(arm_cmd) &&
                    arm_cmd.response.success)
                {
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
    for (int i = 0; i < 100 && ros::ok(); ++i)
    {
        local_pos_pub.publish(takeoff_pose);
        ros::spinOnce();
        rate.sleep();
    }

    // ------------------------------------------------------------------
    // 生成绕货架的矩形巡视航迹
    //   货架中心取 (0.0, 2.5)，货架半尺寸 (1.2, 0.7)（约 2.4m 长 x 1.4m 宽），
    //   安全距离 1.5m，巡视高度 3.0m，每条边 8 个航点。
    //   实际使用时请以 Gazebo 中货架模型的坐标/尺寸为准调整这些参数。
    // ------------------------------------------------------------------
    auto waypoints = generatePatrolTraj(0.0, 2.5,   // 货架中心
                                        1.2, 0.7,   // 货架半长/半宽
                                        1.5,         // 安全距离
                                        3.0,         // 巡视高度
                                        8);          // 每条边航点数

    ROS_INFO("Tracking collision-free patrol trajectory with %zu waypoints",
             waypoints.size());

    // 依次追踪每个航点
    for (size_t i = 0; i < waypoints.size() && ros::ok(); ++i)
    {
        const auto& wp = waypoints[i];
        ROS_INFO("WP %zu/%zu: (%.2f, %.2f, %.2f)",
                 i + 1, waypoints.size(),
                 wp.pose.position.x,
                 wp.pose.position.y,
                 wp.pose.position.z);

        // 每个航点保持 40 个控制周期（20Hz x 2s），等待位置收敛
        for (int k = 0; k < 40 && ros::ok(); ++k)
        {
            local_pos_pub.publish(wp);
            ros::spinOnce();
            rate.sleep();
        }
    }

    ROS_INFO("Patrol complete. Returning to home position...");

    // 返航点：起飞点 (0,0) 正上方，高度与航线保持一致
    geometry_msgs::PoseStamped home_pose;
    home_pose.pose.position.x = 0.0;
    home_pose.pose.position.y = 0.0;
    home_pose.pose.position.z = 3.0;   // 与巡视高度一致
    home_pose.pose.orientation.w = 1.0;

    // 飞回原点上方，保持约 5s 让位置收敛
    ROS_INFO("Flying back to home above takeoff point...");
    for (int i = 0; i < 100 && ros::ok(); ++i)   // 20Hz x 5s
    {
        local_pos_pub.publish(home_pose);
        ros::spinOnce();
        rate.sleep();
    }

    // 切换到 AUTO.LAND 模式，让 PX4 自动垂直降落并上锁
    ROS_INFO("Switching to AUTO.LAND for landing...");
    mavros_msgs::SetMode land_set_mode;
    land_set_mode.request.custom_mode = "AUTO.LAND";

    if (set_mode_client.call(land_set_mode) && land_set_mode.response.mode_sent)
    {
        ROS_INFO("AUTO.LAND enabled");
    }
    else
    {
        ROS_WARN("Failed to switch to AUTO.LAND");
    }

    // 等待降落完成（armed 变为 false 表示已触地上锁）
    ros::Time land_start = ros::Time::now();
    while (ros::ok() && current_state.armed)
    {
        ros::spinOnce();
        rate.sleep();

        // 超时保护：60s 仍未上锁则打印警告并退出等待
        if ((ros::Time::now() - land_start) > ros::Duration(60.0))
        {
            ROS_WARN("Landing timeout, vehicle still armed. Check Gazebo/PX4 state.");
            break;
        }
    }

    if (!current_state.armed)
    {
        ROS_INFO("Landed and disarmed. Mission complete.");
    }

    return 0;
}
