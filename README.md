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
![alt text](imgs/image-2.png)

目前存在一些问题，就是车动起来根本不像。

## day03：让小车动起来更像一点。

为了让小车动起来更加像一点，需要将
```shell
base_link
  └── front_right_wheel
```
改为
```shell
base_link
  └── front_right_steering_link (转向关节)
       └── front_right_wheel (滚动关节)
```

这样就能实现前轮既能转向又能滚动。

![alt text](imgs/image-3.png)

## day04：实现真正的阿克曼运动学控制

```bash
ros2 launch agri_sim_bringup gazebo.launch.py
ros2 launch agri_tractor_control ackermann_control.launch.py
ros2 topic pub /cmd_vel geometry_msgs/msg/Twist "{linear: {x: 10.00}, angular: {z: 5}}"
```
![alt text](imgs/image-4.png)

当你运行第二条命令的时候，`ros2 topic list`才能显示出`/cmd_vel`话题，运行第三条命令后才会动。