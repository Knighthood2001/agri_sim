## day1：搭建仿真环境

```shell
cd agri_sim/day01/ros_ws
colcon build
source install/setup.bash
ros2 launch agri_sim_bringup gazebo.launch.py
```
![alt text](imgs/image.png)
```bash
ros2 topic list
```
![alt text](imgs/image-1.png)

## day02：让小车动起来

```shell
ros2 launch agri_sim_bringup gazebo.launch.py
```

(a) 让后轮转起来（车应前后滑动）
```shell
ros2 topic pub \
  /rear_wheel_velocity_controller/commands \
  std_msgs/msg/Float64MultiArray \
  "{data: [1.0, 1.0]}"
```

(b) 让前轮打方向（不一定走弧线，但轮子会转）
```shell
ros2 topic pub \
  /front_steering_position_controller/commands \
  std_msgs/msg/Float64MultiArray \
  "{data: [0.3, 0.3]}"
```
![alt text](image-2.png)

目前存在一些问题，就是车动起来根本不像。