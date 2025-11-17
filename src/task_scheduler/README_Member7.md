# 成员7 路径规划模块交付物
## 代码位置
- 调度节点：scripts/task_scheduler_node.py
- 路径规划节点：scripts/path_planner_node.py

## 功能说明
1. 调度节点：接收服务请求（/book_return/set_target_shelf），将货架参数（layer/grid）转换为世界坐标并发布
2. 路径规划节点：订阅目标坐标，控制小车完成转向、移动、归位动作

## 启动方式
1. 启动调度节点：rosrun task_scheduler task_scheduler_node.py
2. 启动路径规划节点：rosrun task_scheduler path_planner_node.py
