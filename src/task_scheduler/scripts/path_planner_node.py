#!/usr/bin/env python  
# -*- coding: utf-8 -*-
import rospy
from geometry_msgs.msg import Twist, PoseStamped
from nav_msgs.msg import Odometry
import math

class PathPlanner:
    def __init__(self):
        rospy.init_node('path_planner_node', anonymous=True)
        
        # 订阅目标坐标
        self.target_sub = rospy.Subscriber('/book_return/target_coords', PoseStamped, self.target_callback)
        
        # 发布速度指令
        self.cmd_vel_pub = rospy.Publisher('/cmd_vel', Twist, queue_size=10)  # 去掉/book_return前缀
        
        # 订阅里程计
        self.odom_sub = rospy.Subscriber('/odom', Odometry, self.odom_callback)  # 去掉/book_return前缀
        
        # 存储坐标和角度
        self.target_x = None
        self.target_y = None
        self.current_x = 0.0
        self.current_y = 0.0
        self.current_yaw = 0.0
        
        # 控制参数
        self.linear_speed = 0.2
        self.angular_speed = 0.5
        self.dist_tol = 0.05
        self.angle_tol = 0.1
        
        rospy.loginfo("路径规划节点启动成功！")

    def odom_callback(self, msg):
        self.current_x = msg.pose.pose.position.x
        self.current_y = msg.pose.pose.position.y
        q = msg.pose.pose.orientation
        self.current_yaw = math.atan2(2*(q.w*q.z + q.x*q.y), 1-2*(q.y**2 + q.z**2))

    def target_callback(self, msg):
        self.target_x = msg.pose.position.x
        self.target_y = msg.pose.position.y
        rospy.loginfo("收到目标坐标：x=%.2f, y=%.2f" % (self.target_x, self.target_y))
        self.execute_path()

    def calc_dist(self):
        return math.hypot(self.target_x - self.current_x, self.target_y - self.current_y)

    def calc_target_yaw(self):
        return math.atan2(self.target_y - self.current_y, self.target_x - self.current_x)

    def turn_to_target(self):
        rospy.loginfo("开始转向目标...")
        target_yaw = self.calc_target_yaw()
        yaw_diff = target_yaw - self.current_yaw
        yaw_diff = math.atan2(math.sin(yaw_diff), math.cos(yaw_diff))
        
        twist = Twist()
        twist.angular.z = self.angular_speed if yaw_diff > 0 else -self.angular_speed
        
        while abs(yaw_diff) > self.angle_tol and not rospy.is_shutdown():
            self.cmd_vel_pub.publish(twist)
            yaw_diff = self.calc_target_yaw() - self.current_yaw
            yaw_diff = math.atan2(math.sin(yaw_diff), math.cos(yaw_diff))
        
        twist.angular.z = 0.0
        self.cmd_vel_pub.publish(twist)
        rospy.loginfo("转向完成！")

    def move_straight(self):
        rospy.loginfo("开始直线移动...")
        twist = Twist()
        twist.linear.x = self.linear_speed
        
        while self.calc_dist() > self.dist_tol and not rospy.is_shutdown():
            self.cmd_vel_pub.publish(twist)
        
        twist.linear.x = 0.0
        self.cmd_vel_pub.publish(twist)
        rospy.loginfo("到达目标位置！")

    def execute_path(self):
        if self.target_x is None or self.target_y is None:
            rospy.logerr("未收到目标坐标！")
            return
        self.turn_to_target()
        self.move_straight()
        rospy.loginfo("[归位动作触发] 图书已归位！")

if __name__ == '__main__':
    try:
        planner = PathPlanner()
        rospy.spin()
    except rospy.ROSInterruptException:
        rospy.loginfo("路径规划节点关闭。")
