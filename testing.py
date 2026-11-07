import math

target_point = (56, 90)
d = 112.5

arm_length = 80
forearm_length = 120

def ik_function(target):
    # Solve Left Side
    c1 = math.sqrt(target[0]**2 + target[1]**2)
    a1 = math.atan2(target[1], target[0])
    a2 = math.acos((arm_length**2 + c1**2 - forearm_length**2) / (2 * arm_length * forearm_length))
    a3 = a1 + a2
    a4 = -1 * math.acos((arm_length**2 + forearm_length**2 - c1**2) / (2 * arm_length * forearm_length))

    # Solve Right Side
    e = d - target[0]
    c2 = math.sqrt(e**2 + target[1]**2)
    b1 = math.atan2(target[1], e)
    b2 = math.acos((arm_length**2 + c2**2 - forearm_length**2) / (2 * arm_length * c2))
    b3 = math.radians(180) - (b1 + b2)
    b4 = math.acos((arm_length**2 + forearm_length**2 - c2**2) / (2 * arm_length * forearm_length))

    return a3, a4, b3, b4

def main():
    left_arm_angle, left_forearm_angle, right_arm_angle, right_forearm_angle = ik_function(target_point)

    print(f"Left Arm Angle: {math.degrees(left_arm_angle)} °")
    print(f"Left Forearm Angle: {math.degrees(left_forearm_angle)} °")
    print(f"Right Arm Angle: {math.degrees(right_arm_angle)} °")
    print(f"Right Forearm Angle: {math.degrees(right_forearm_angle)} °")


if __name__ == "__main__":
    main()
