#!/usr/bin/env python
# -*- coding: utf-8 -*-
import rospy
from geometry_msgs.msg import Twist, PoseStamped  # 去掉Odometry，它不在这
from nav_msgs.msg import Odometry  # 新增这行，从nav_msgs里导入Odometry
from std_msgs.msg import Bool
from task_scheduler.srv import SetTargetShelf, SetTargetShelfResponse

class TaskScheduler:
    def __init__(self):
        rospy.init_node('task_scheduler_node', anonymous=True)
        
        # 发布目标坐标给路径规划节点
        self.target_coords_pub = rospy.Publisher('/book_return/target_coords', PoseStamped, queue_size=10)
        
        # 注册设置目标的服务（供外部调用）
        self.set_target_srv = rospy.Service('/book_return/set_target_shelf', SetTargetShelf, self.set_target_callback)
        
        # 预设书架坐标映射（根据实际场景调整，这里是示例）
        self.shelf_coords = {1: 0.5, 2: 1.0, 3: 1.5}  # 层号→z坐标
        self.grid_x = {1: 0.2, 2: 0.4, 3: 0.6}  # 格号→x坐标（示例值）
        
        rospy.loginfo("调度节点启动成功！")

    def set_target_callback(self, req):
        # 解析请求的层和格
        layer = req.layer
        grid = req.grid
        
        # 检查层和格是否有效
        if layer not in self.shelf_coords or grid not in self.grid_x:
            return SetTargetShelfResponse(False, "无效的层号或格号！")
        
        # 计算目标坐标（y固定为2.0，根据你的场景改）
        target_x = self.grid_x[grid]
        target_y = 2.0
        target_z = self.shelf_coords[layer]
        
        # 发布目标坐标给路径规划节点
        target_msg = PoseStamped()
        target_msg.pose.position.x = target_x
        target_msg.pose.position.y = target_y
        target_msg.pose.position.z = target_z
        self.target_coords_pub.publish(target_msg)
        
        # 替换f-string为Python 2支持的格式化
        rospy.loginfo("已发布目标坐标：x=%.2f, y=%.2f, z=%.2f" % (target_x, target_y, target_z))
        # 替换f-string为Python 2支持的格式化（层和格为整数，用%d）
        return SetTargetShelfResponse(True, "目标设置成功：层%d，格%d" % (layer, grid))

if __name__ == '__main__':
    try:
        scheduler = TaskScheduler()
        rospy.spin()
    except rospy.ROSInterruptException:
        rospy.loginfo("调度节点关闭。")
