# Copyright 2026, Evan Palmer
#
# Permission is hereby granted, free of charge, to any person obtaining a copy
# of this software and associated documentation files (the "Software"), to deal
# in the Software without restriction, including without limitation the rights
# to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
# copies of the Software, and to permit persons to whom the Software is
# furnished to do so, subject to the following conditions:
#
# The above copyright notice and this permission notice shall be included in
# all copies or substantial portions of the Software.
#
# THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
# IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
# FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL
# THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
# LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
# OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN
# THE SOFTWARE.

from typing import Any

import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile
from sensor_msgs.msg import Joy


class TriggerButtons(Node):
    """Republish joystick messages with the triggers appended as buttons.

    The Xbox controller reports LT and RT as axes that read 0.0 until first touched, then
    +1.0 released and -1.0 fully pressed. joy_teleop only activates an axis command at
    exactly +1.0, so a trigger command would fire on release. This appends LT and RT, in
    that order, as buttons after the controller's own buttons; with 11 buttons, they are
    buttons 11 and 12. A trigger counts as pressed past about three quarters of its travel.
    """

    def __init__(self):
        super().__init__("trigger_buttons")

        self.lt_axis = self.declare_parameter("lt_axis", 2).value
        self.rt_axis = self.declare_parameter("rt_axis", 5).value

        # keep only the latest message so that a stall doesn't replay old presses
        qos = QoSProfile(depth=1)
        self.joy_pub = self.create_publisher(Joy, "joy_triggers", qos)
        self.joy_sub = self.create_subscription(Joy, "joy", self.joy_cb, qos)

    def joy_cb(self, msg: Joy) -> None:
        lt = msg.axes[self.lt_axis] if len(msg.axes) > self.lt_axis else 1.0
        rt = msg.axes[self.rt_axis] if len(msg.axes) > self.rt_axis else 1.0

        msg.buttons = list(msg.buttons) + [int(lt < -0.5), int(rt < -0.5)]
        self.joy_pub.publish(msg)


def main(args: Any = None):
    rclpy.init(args=args)
    node = TriggerButtons()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()
