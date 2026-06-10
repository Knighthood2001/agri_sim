#include "rclcpp/rclcpp.hpp"
#include "agri_tractor_control/ackermann_model.hpp"

int main(int argc, char ** argv)
{
  rclcpp::init(argc, argv);
  auto node = std::make_shared<AckermannController>();
  rclcpp::spin(node);
  rclcpp::shutdown();
  return 0;
}