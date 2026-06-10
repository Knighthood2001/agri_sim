#include "agri_tractor_control/ackermann_model.hpp"
#include <cmath>


AckermannController::AckermannController(): Node("ackermann_controller")
{
  // === parameters ===
  wheel_base_     = this->declare_parameter("wheel_base", 2.4);  // 没有写就用后面的默认值
  wheel_radius_   = this->declare_parameter("wheel_radius", 0.5);
  max_steer_      = this->declare_parameter("max_steering_angle", 0.5);
  max_vel_        = this->declare_parameter("max_linear_velocity", 2.0);
  steering_ratio_ = this->declare_parameter("steering_ratio", 1.0);
  min_linear_velocity_ = this->declare_parameter("min_linear_velocity", 0.05);
  low_speed_hold_factor_ = this->declare_parameter("low_speed_hold_factor", 1.5);
  front_track_width_ = this->declare_parameter("front_track_width", 1.6);

  // 初始转角为 0，保证系统刚启动安全
  last_steering_angle_ = 0.0;


  std::string rl, rr, fl, fr;
  rl = this->declare_parameter("rear_left_wheel_joint", "rear_left_wheel_joint");
  rr = this->declare_parameter("rear_right_wheel_joint", "rear_right_wheel_joint");
  fl = this->declare_parameter("front_left_steer_joint", "front_left_steer_joint");
  fr = this->declare_parameter("front_right_steer_joint", "front_right_steer_joint");

  // === publishers ===
  rear_left_vel_pub_  = create_publisher<std_msgs::msg::Float64>("/" + rl + "/commands", 10);   
  rear_right_vel_pub_ = create_publisher<std_msgs::msg::Float64>("/" + rr + "/commands", 10);
  front_left_steer_pub_  = create_publisher<std_msgs::msg::Float64>("/" + fl + "/commands", 10);
  front_right_steer_pub_ = create_publisher<std_msgs::msg::Float64>("/" + fr + "/commands", 10);
  center_steer_pub_ = create_publisher<std_msgs::msg::Float64MultiArray>("/front_steering_position_controller/commands", 10);  //为配合仿真，只是考虑中轴线上的虚拟转角
  run_vel_pub_ = create_publisher<std_msgs::msg::Float64MultiArray>("/rear_wheel_velocity_controller/commands", 10);                                     //为配合仿真，2个后轮速度默认相同
  // === subscriber ===
  cmd_vel_sub_ = create_subscription<geometry_msgs::msg::Twist>(
    "/cmd_vel", 10,
    std::bind(&AckermannController::cmdVelCallback, this, std::placeholders::_1)
  );

  RCLCPP_INFO(this->get_logger(), "Ackermann controller started.");
}

void AckermannController::cmdVelCallback(const geometry_msgs::msg::Twist::SharedPtr msg)
{
  double v = std::clamp(msg->linear.x, -max_vel_, max_vel_);
  double w = msg->angular.z;

  // ===============================
  // 1. 中心（虚拟单轨）转向角计算
  // ===============================
  double steering_center = last_steering_angle_;

  const double v_threshold = min_linear_velocity_ * low_speed_hold_factor_;

  if (std::abs(v) >= v_threshold)
  {
    if (std::abs(w) > 1e-4)
    {
      // Ackermann 单轨模型：delta = atan(L * w / v)
      steering_center = std::atan(w * wheel_base_ / v);
      steering_center *= steering_ratio_;
    }
    else
    {
      steering_center = 0.0;
    }

    // 前轮最大转角保护
    steering_center = std::clamp(
      steering_center, -max_steer_, max_steer_);

    // 只在“有效速度区间”更新历史值
    last_steering_angle_ = steering_center;
  }
  // else:
  // 低速区：保持上一次转角，避免 w / v 奇异性和抖动

  // =====================================
  // 2. Ackermann 几何：左右前轮差异转角
  // =====================================
  double steer_left = 0.0;
  double steer_right = 0.0;

  if (std::abs(steering_center) > 1e-4)
  {
    // 转弯半径（车辆中心）
    double R = wheel_base_ / std::tan(steering_center);

    if (steering_center > 0.0)    //实际工程上 需要根据实际情况来确定正负号
    {
      // 左转：左轮为内侧，右轮为外侧
      steer_left  = std::atan(wheel_base_ / (R - front_track_width_ / 2.0));
      steer_right = std::atan(wheel_base_ / (R + front_track_width_ / 2.0));
    }
    else
    {
      // 右转：右轮为内侧，左轮为外侧
      steer_left  = std::atan(wheel_base_ / (R + front_track_width_ / 2.0));
      steer_right = std::atan(wheel_base_ / (R - front_track_width_ / 2.0));
    }

    // 再做一次安全裁剪（防止极限几何）
    steer_left  = std::clamp(steer_left,  -max_steer_, max_steer_);
    steer_right = std::clamp(steer_right, -max_steer_, max_steer_);

    RCLCPP_INFO_THROTTLE(this->get_logger(), 
                         *this->get_clock(),    
                         1000,    
                        "Ackermann check: R_center=%.3f, R_left=%.3f, R_right=%.3f",
                        steering_center, steer_left, steer_right
    );
  }
  // else:
  // steering_center ≈ 0 → 直行，左右轮转角均为 0

  // ===============================
  // 3. 后轮角速度（驱动）
  // ===============================
  double wheel_angular_vel = v / wheel_radius_;

  std_msgs::msg::Float64 vel_msg;
  std_msgs::msg::Float64 steer_left_msg;
  std_msgs::msg::Float64 steer_right_msg;
  std_msgs::msg::Float64MultiArray center_steer_msg;
  std_msgs::msg::Float64MultiArray run_vel_msg;

  vel_msg.data = wheel_angular_vel;
  steer_left_msg.data  = steer_left;
  steer_right_msg.data = steer_right;
  center_steer_msg.data = {steer_left, steer_right};  //第一个参数是左轮，第二个参数是右轮
                                                      //仿照：ros2 topic pub  /front_steering_position_controller/commands  std_msgs/msg/Float64MultiArray "{data: [0.3, 0.3]}"
  run_vel_msg.data = {wheel_angular_vel, wheel_angular_vel};   //意思是后面两个轮子的转速一样，第一个参数是左轮，第二个参数是右轮，
                                                              //仿照ros2 topic pub /rear_wheel_velocity_controller/commands  std_msgs/msg/Float64MultiArray "{data: [1.0, 1.0]}"

  RCLCPP_INFO_THROTTLE(this->get_logger(), 
                       *this->get_clock(),    
                       1000,    
                       "Ackermann check: vel_left=%.3f, vel_right=%.3f, steer_left=%.3f, steer_right=%.3f",
                       vel_msg.data, vel_msg.data, steer_left_msg.data, steer_right_msg.data);

  rear_left_vel_pub_->publish(vel_msg);
  rear_right_vel_pub_->publish(vel_msg);
  front_left_steer_pub_->publish(steer_left_msg);
  front_right_steer_pub_->publish(steer_right_msg);
  center_steer_pub_->publish(center_steer_msg);
  run_vel_pub_->publish(run_vel_msg);
}