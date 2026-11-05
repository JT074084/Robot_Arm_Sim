import pygame
import math

pygame.init()
screen = pygame.display.set_mode((1200, 1000))
clock = pygame.time.Clock()

DT = 1/60

SCALE = 5
ORIGIN = ((screen.get_width() / 2) - 200, screen.get_height() / 2)

# The function that takes in real world coordinates and returns the pygame pixle values
def to_screen(p):
    return (ORIGIN[0] + p[0] * SCALE, ORIGIN[1] - p[1] * SCALE)

# The function that takes in pixle coordinates and returns real world coordinates
def to_world(px, py):
    return pygame.Vector2((px - ORIGIN[0]) / SCALE, (ORIGIN[1] - py) / SCALE)

# Rectangle Stuff
V = pygame.Vector2

arm_l, arm_h = 30, 5 # Arm length and width
forearm_l, forearm_h = 20, 5 # Forearm length and width

# Arm Corner Points
arm_corners = [
    V(0, -arm_h/2),
    V(arm_l, -arm_h/2),
    V(arm_l, arm_h/2),
    V(0, arm_h/2)
]
# Forearm Corner Points
forearm_corners = [
    V(0, -forearm_h/2),
    V(forearm_l, -forearm_h/2),
    V(forearm_l, forearm_h/2),
    V(0, forearm_h/2)
]

# Left arm pivot point
left_pivot = V(0,0)
# Right arm pivot point
right_pivot = V(30,0)

arm_angle = 0.5 # This is the rotation angle of the first link in Radians
forearm_angle = 0.5 # Second link rotation angle
target = V((10, 10))

TURN_RATE = 2.0 # This is how many radians it will turn per second
MOVE_RATE = 1.0 # This is how many meters ther link will move per second

ELBOW_SIGN = -1 # This determines the direction of the elbow, 1 or -1
hand_target = target.copy()
HAND_SPEED = 50

# Function for drawing the first link and returning the next pivot point on it
def draw_link(pivot, angle, color, length, corners):
    world_points = [pivot + c.rotate_rad(angle) for c in corners] # Rotates all the points of the rectangle and updates it witht he inital pivot point
    pygame.draw.polygon(screen, color, [to_screen(p) for p in world_points])
    # The next pivot point is going to be on the end of the first link (L)
    tip = pivot + V(length, 0).rotate_rad(angle)
    return tip

def inverse_kinematics(elbow_direction, click_target, pivot_point):
    dist = (click_target - pivot_point).length() # Figures our how far the target is from the base/main pivot point
    reachable = dist <= arm_l + forearm_l # Returns a True or False if the clicked point is even reachable

    # Inverse Kinematics
    d = hand_target - pivot_point
    reach_dist = min(d.length(), arm_l + forearm_l)

    c2 = (reach_dist**2 - arm_l**2 - forearm_l**2) / (2 * arm_l * forearm_l)
    c2 = max(-1.0, min(1.0, c2))
    forearm_angle1 = elbow_direction * math.acos(c2)
    arm_angle1 = math.atan2(d.y, d.x) - math.atan2(forearm_l * math.sin(forearm_angle1), arm_l + forearm_l * math.cos(forearm_angle1))

    return reachable, arm_angle1, forearm_angle1


running = True
while running:
    # Step 1: The look step
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.MOUSEBUTTONDOWN:
            target = to_world(*event.pos)

    step = target - hand_target
    if step.length() > HAND_SPEED * DT:
        hand_target += step.normalize() * HAND_SPEED * DT
    else:
        hand_target = target.copy()

    # Step 2: The thinking math stage
    left_arm_reachable, left_arm_angle, left_forearm_angle = inverse_kinematics(-1, target, left_pivot)
    right_arm_reachable, right_arm_angle, right_forearm_angle = inverse_kinematics(1, target, right_pivot)

    # keys = pygame.key.get_pressed()
    # angle += (keys[pygame.K_UP] - keys[pygame.K_DOWN]) * TURN_RATE * DT
    # angle2 += (keys[pygame.K_LEFT] - keys[pygame.K_RIGHT]) * TURN_RATE * DT

    # Step 3: The drawing step
    screen.fill("black")
    # Reach limit circle
    pygame.draw.circle(screen, (60, 60, 70), to_screen(left_pivot), (arm_l + forearm_l) * SCALE, 1)
    pygame.draw.circle(screen, (60, 60, 70), to_screen(right_pivot), (arm_l + forearm_l) * SCALE, 1)
    left_target_color = "limegreen" if left_arm_reachable else "crimson"
    right_target_color = "limegreen" if right_arm_reachable else "crimson"
    pygame.draw.circle(screen, left_target_color, to_screen(target), 10, 2)
    pygame.draw.circle(screen, right_target_color, to_screen(target), 15, 2)

    # Arm Sketch and pivot circle (Both first link pivot and second link pivot point)
    left_arm_tip = draw_link(left_pivot, left_arm_angle, "orange", arm_l, arm_corners) # First link and second pivot point
    left_forearm_tip = draw_link(left_arm_tip, left_arm_angle + left_forearm_angle, "skyblue", forearm_l, forearm_corners) # Forearm link and third pivot point

    right_arm_tip = draw_link(right_pivot, right_arm_angle, "orange", arm_l, arm_corners)
    right_forearm_tip = draw_link(right_arm_tip, right_arm_angle + right_forearm_angle, "skyblue", forearm_l, forearm_corners)


    pygame.draw.circle(screen, "white", to_screen(left_pivot), 6) # First Pivot
    pygame.draw.circle(screen, "white", to_screen(left_arm_tip), 6) # Second Pivot
    pygame.draw.circle(screen, "red", to_screen(left_forearm_tip), 6)

    pygame.draw.circle(screen, "white", to_screen(right_pivot), 6) # First Pivot
    pygame.draw.circle(screen, "white", to_screen(right_arm_tip), 6) # Second Pivot
    pygame.draw.circle(screen, "red", to_screen(right_forearm_tip), 6)

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
