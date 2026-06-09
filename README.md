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