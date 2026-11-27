#!/usr/bin/env python3
"""Drive the simulated platform to a selected parking slot and return home."""

import math

import rospy
import tf.transformations as tft
from geometry_msgs.msg import Twist
from nav_msgs.msg import Odometry


class ParkingPlatformMaster:
    def __init__(self, slot):
        if slot not in range(1, 7):
            raise ValueError("Slot must be an integer from 1 to 6.")

        rospy.init_node("parking_master_node")

        self.cmd_pub = rospy.Publisher("/cmd_vel", Twist, queue_size=10)
        self.odom_received = False
        self.odom_sub = rospy.Subscriber("/odom", Odometry, self.odom_cb)

        self.slot = slot
        # The six slot centre coordinates are x = 2, 6, 10, 14, 18, 22 m.
        self.slot_x = 2.0 + (slot - 1) * 4.0
        self.park_y = 6.8

        self.state = "GO_TO_SLOT"
        self.x = 0.0
        self.y = 0.0
        self.yaw = 0.0
        self.home_x = 0.0
        self.home_saved = False

    @staticmethod
    def normalize(angle):
        return math.atan2(math.sin(angle), math.cos(angle))

    def odom_cb(self, msg):
        self.x = msg.pose.pose.position.x
        self.y = msg.pose.pose.position.y

        q = msg.pose.pose.orientation
        _, _, self.yaw = tft.euler_from_quaternion([q.x, q.y, q.z, q.w])

        if not self.home_saved:
            self.home_x = self.x
            self.home_saved = True
        self.odom_received = True

    def stop_robot(self):
        self.cmd_pub.publish(Twist())

    def run(self):
        rate = rospy.Rate(10)

        # Do not start moving until the simulator has supplied valid odometry.
        wait_start = rospy.Time.now()
        while not rospy.is_shutdown() and not self.odom_received:
            if (rospy.Time.now() - wait_start).to_sec() > 15.0:
                rospy.logerr("No /odom messages received within 15 seconds.")
                self.stop_robot()
                return
            rate.sleep()

        rospy.loginfo("Starting autonomous parking sequence for slot %d.", self.slot)

        try:
            while not rospy.is_shutdown():
                twist = Twist()

                if self.state == "GO_TO_SLOT":
                    twist.linear.x = 0.8
                    twist.angular.z = -0.6 * self.yaw
                    if self.x >= self.slot_x:
                        rospy.loginfo("Reached the approach position for slot %d.", self.slot)
                        self.state = "TURN"

                elif self.state == "TURN":
                    error = self.normalize((math.pi / 2.0) - self.yaw)
                    if abs(error) < 0.05:
                        rospy.loginfo("Aligned with parking slot.")
                        self.state = "PARK"
                    else:
                        twist.angular.z = 0.4 * error

                elif self.state == "PARK":
                    twist.linear.x = 0.25
                    if self.y >= self.park_y:
                        rospy.loginfo("Parking position reached.")
                        self.state = "REVERSE"

                elif self.state == "REVERSE":
                    twist.linear.x = -0.6
                    if self.y <= 0.5:
                        self.state = "TURN_HOME"

                elif self.state == "TURN_HOME":
                    error = self.normalize(0.0 - self.yaw)
                    if abs(error) < 0.05:
                        self.state = "GO_HOME"
                    else:
                        twist.angular.z = 0.4 * error

                elif self.state == "GO_HOME":
                    twist.linear.x = -0.8
                    if self.x <= self.home_x + 0.2:
                        rospy.loginfo("Mission complete. Platform returned to its starting area.")
                        self.state = "STOP"

                elif self.state == "STOP":
                    self.stop_robot()
                    break

                self.cmd_pub.publish(twist)
                rate.sleep()
        finally:
            # Stop the platform even if the node is interrupted.
            self.stop_robot()


if __name__ == "__main__":
    try:
        raw_slot = input("Enter parking slot (1-6): ").strip()
        slot = int(raw_slot)
        if slot not in range(1, 7):
            raise ValueError("Please enter a slot number from 1 to 6.")
        ParkingPlatformMaster(slot).run()
    except ValueError as exc:
        print("Invalid slot:", exc)
    except rospy.ROSInterruptException:
        pass
