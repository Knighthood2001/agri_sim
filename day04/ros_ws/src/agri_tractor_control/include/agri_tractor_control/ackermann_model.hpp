#pragma once

#include <rclcpp/rclcpp.hpp>
#include <geometry_msgs/msg/twist.hpp>
#include <std_msgs/msg/float64.hpp>

// 必须包含完整的头文件（Float64MultiArray在MultiArray相关头文件里）
#include <std_msgs/msg/float64_multi_array.hpp>
// 命名空间引用
//using std_msgs::msg::Float64MultiArray;


class AckermannController : public rclcpp::Node
{
public:
  AckermannController();

private:
  void cmdVelCallback(const geometry_msgs::msg::Twist::SharedPtr msg);

  // publishers
  rclcpp::Publisher<std_msgs::msg::Float64>::SharedPtr rear_left_vel_pub_;  // 左后轮速度发布
  rclcpp::Publisher<std_msgs::msg::Float64>::SharedPtr rear_right_vel_pub_;
  rclcpp::Publisher<std_msgs::msg::Float64>::SharedPtr front_left_steer_pub_; // 左前轮转向发布
  rclcpp::Publisher<std_msgs::msg::Float64>::SharedPtr front_right_steer_pub_;
  rclcpp::Publisher<std_msgs::msg::Float64MultiArray>::SharedPtr center_steer_pub_;
  rclcpp::Publisher<std_msgs::msg::Float64MultiArray>::SharedPtr run_vel_pub_;

  rclcpp::Subscription<geometry_msgs::msg::Twist>::SharedPtr cmd_vel_sub_;

  // parameters
  double wheel_base_;
  double wheel_radius_;
  double max_steer_;
  double max_vel_;
  double steering_ratio_;
  double last_steering_angle_;
  double min_linear_velocity_;
  double low_speed_hold_factor_;
  double front_track_width_;
};