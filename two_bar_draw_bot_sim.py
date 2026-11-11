import pygame
import pygame_widgets
from pygame_widgets.button import Button
import math
import json

pygame.init()
screen = pygame.display.set_mode((1200, 1000)) # Screen Size
clock = pygame.time.Clock()

DT = 1/60 # Used to figure out how far things should move per frame

SCALE = 2 # Scale in mm, so 2 pixles = 1 mm
ORIGIN = ((screen.get_width() / 2) - 110, screen.get_height() / 2) # The mm origin, here the x is offset 200 pixles so the 0,0 point is on the left arm shoulder pivot point

V = pygame.Vector2 # Easy shortcut for creating Vector2

d = 112.5 # Distance between the two arms

arm_l, arm_h = 70, 11 # Arm length and width
forearm_l, forearm_h = 110, 11 # Forearm length and width

# == HUD ==
font = pygame.font.SysFont("consolas", 16)
text_lines = []

# Record/Save Drawing
record_drawing = False

def record_drawing_func(): # Function for toggling on and off save
    global record_drawing
    record_drawing = not record_drawing

    # update button apperance
    record_toggle_button.setText(f"Recording: {"ON" if record_drawing else "OFF"}")
    record_toggle_button.inactiveColour = (45, 186, 82) if record_drawing else (209, 72, 56)
    record_toggle_button.hoverColour = (35, 232, 87) if record_drawing else (237, 55, 33)

record_toggle_button = Button(
    screen, 1000, 90, 180, 60,
    text=f"Recording: {"ON" if record_drawing else "OFF"}",
    font=font,
    fontSize=15,
    inactiveColour=(45, 186, 82) if record_drawing else (209, 72, 56),
    pressedColour=(35, 232, 87) if record_drawing else (237, 55, 33),
    hoverColour=(35, 232, 87) if record_drawing else (237, 55, 33),
    onClick=lambda: record_drawing_func()
)

# Drawing Lines
draw = False
last_point = None
line_storage_count = -1
line_point_storage = []
temp_point_storage = V(0,0)

def toggle_draw():
    global draw
    draw = not draw

    # update button apperance
    draw_toggle_button.setText(f"Drawing: {"Active" if draw else "Unactive"}")
    draw_toggle_button.inactiveColour = (45, 186, 82) if draw else (209, 72, 56)
    draw_toggle_button.hoverColour = (35, 232, 87) if draw else (237, 55, 33)

    if draw:
        line_point_storage.append([to_screen(temp_point_storage), to_screen(temp_point_storage)])
        global line_storage_count
        line_storage_count += 1

draw_toggle_button = Button(
    screen, 1000, 20, 180, 60,
    text=f"Drawing: {"Active" if draw else "Unactive"}",
    font=font,
    fontSize=15,
    inactiveColour=(45, 186, 82) if draw else (209, 72, 56),
    pressedColour=(35, 232, 87) if draw else (237, 55, 33),
    hoverColour=(35, 232, 87) if draw else (237, 55, 33),
    onClick=lambda: toggle_draw()
)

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
right_pivot = V(d,0)

# Initial Target Point
target = V((56, 90))

TURN_RATE = 2.0 # This is how many radians it will turn per second
ELBOW_SIGN = -1 # This determines the direction of the elbow, 1 or -1
hand_target = target.copy()
HAND_SPEED = 80 # Determines how many pixles the arm will move per frame

# Reach Box | Hard Coded
reach_box_corners = [
    V(0, (arm_l - forearm_l) + 5 if arm_l >= forearm_l else (forearm_l - arm_l) + 5),
    V(d, (arm_l - forearm_l) + 5 if arm_l >= forearm_l else (forearm_l - arm_l) + 5), 
    V(d, (arm_l - forearm_l) + 95 if arm_l >= forearm_l else (forearm_l - arm_l) + 95),
    V(0, (arm_l - forearm_l) + 95 if arm_l >= forearm_l else (forearm_l - arm_l) + 95)
]

startup = True # Used to activate startup sequence
startup_corner_count = 0 # Used to go through all the corners of the reach box
startup_point_done = True # Used to know if the current start up point is done and if the next one should go

# == FUNCTIONS ==
# The function that takes in real world coordinates and returns the pygame pixle values
def to_screen(p):
    return (ORIGIN[0] + p[0] * SCALE, ORIGIN[1] - p[1] * SCALE)

# The function that takes in pygame pixle coordinates and returns real world coordinates
def to_world(px, py):
    return pygame.Vector2((px - ORIGIN[0]) / SCALE, (ORIGIN[1] - py) / SCALE)

# Function for drawing a link and returning the next pivot point on it
def draw_link(pivot, angle, color, length, corners):
    world_points = [pivot + c.rotate_rad(angle) for c in corners] # Rotates all the points of the rectangle and updates it witht he inital pivot point
    pygame.draw.polygon(screen, color, [to_screen(p) for p in world_points])
    # The next pivot point is going to be on the end of the first link (L)
    tip = pivot + V(length, 0).rotate_rad(angle)
    return tip

# Function for checking of a point is reachable
def is_reachable(click_target, return_two_values = False):
    # Left Arm Check
    left_dist = (click_target - left_pivot).length()
    out_reachable_left = left_dist <= arm_l + forearm_l
    in_reachable_left = (left_dist >= arm_l - forearm_l) if arm_l >= forearm_l else (left_dist >= forearm_l - arm_l)
    left_reachable = True if out_reachable_left == in_reachable_left else False
    # Right Arm Check
    right_dist = (click_target - right_pivot).length()
    out_reachable_right = right_dist <= arm_l + forearm_l
    in_reachable_right = (right_dist >= arm_l - forearm_l) if arm_l >= forearm_l else (right_dist >= forearm_l - arm_l)
    right_reachable = True if out_reachable_right == in_reachable_right else False

    if return_two_values:
        return left_reachable, right_reachable

    return True if left_reachable == True and right_reachable == True else False

# Function for taking in target point and doing inverse kinematics to figure out all joint angles to reach that point
def inverse_kinematics(target_point):
    # Solve Left Side
    c1 = math.sqrt(target_point[0]**2 + target_point[1]**2)
    a1 = math.atan2(target_point[1],target_point[0])
    a2 = math.acos((arm_l**2 + c1**2 - forearm_l**2) / (2 * arm_l * c1))
    a3 = a1 + a2
    a4 = -1 * math.acos((arm_l**2 + forearm_l**2 - c1**2) / (2 * arm_l * forearm_l))

    # Solve Right Side
    e = d - target_point[0]
    c2 = math.sqrt(e**2 + target_point[1]**2)
    b1 = math.atan2(target_point[1],e)
    b2 = math.acos((arm_l**2 + c2**2 - forearm_l**2) / (2 * arm_l * c2))
    b3 = math.radians(180) - (b1 + b2)
    b4 = 1 * math.acos((arm_l**2 + forearm_l**2 - c2**2) / (2 * arm_l * forearm_l))

    return a3, a4, b3, b4

# Main Drawing Loop
running = True
while running:
    # == Step 1: The look step ==
    events = pygame.event.get()
    for event in events:
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.MOUSEBUTTONDOWN:
            target = to_world(*event.pos)

    # == Step 2: The thinking math stage ==
    # Start Up Sequence
    if startup and startup_point_done:
        if startup_corner_count < 5:
            if startup_corner_count == 1:
                toggle_draw()
            elif startup_corner_count == 4: # Move back to that starting point to complete the rectangle
                reach_box_corners.append(V(0, (arm_l - forearm_l) + 5 if arm_l >= forearm_l else (forearm_l - arm_l) + 5))
            startup_point_done = False
            target = reach_box_corners[startup_corner_count]
            startup_corner_count += 1
        else:
            del reach_box_corners[-1] # Reset Reach Box by removing the last item from it
            toggle_draw() # Stop Drawing
            # Go to middle point ans finish start up
            target = V((reach_box_corners[0] - reach_box_corners[1]).length() / 2, (reach_box_corners[0] + reach_box_corners[3]).length() / 2) # Dynamically goes to the middle of the reach box after the start up sequnce is done
            startup = False
        
    # Check if selected point is reachable and run inverse kinematics
    left_point_reachable, right_point_reachable = is_reachable(target, return_two_values=True)
    if is_reachable(target):
        # This makes the simulation smoothly move the arms to the point instead of just instantly jumping to that point
        step = target - hand_target
        if step.length() > HAND_SPEED * DT:
            # Save Last point and it to storage list for drawing
            last_point = hand_target
            if draw:
                line_point_storage[line_storage_count].append(to_screen((last_point[0], last_point[1])))
            # Check to see if the next point is reachable and if it isn't, stop
            next_point = hand_target.copy() + (step.normalize() * HAND_SPEED * DT)
            if not is_reachable(next_point):
                print("ERROR: Hit Unreachable Zone")
                target = hand_target
                continue

            hand_target += step.normalize() * HAND_SPEED * DT # If the point was reachable then we need to go to the next step
            if draw:
                line_point_storage[line_storage_count].append(to_screen((hand_target[0], hand_target[1]))) # Add current poin to list | This technically makes it have duplicate points in the list

            temp_point_storage = hand_target
        else:
            hand_target = target.copy() # Save the target point as the last step when in range
            if startup:
                startup_point_done = True

        # Inverse kinematics
        left_arm_angle, left_forearm_angle, right_arm_angle, right_forearm_angle = inverse_kinematics(hand_target)

    # == Step 3: The drawing step ==
    screen.fill("black")
    # Reach limit circles
    pygame.draw.circle(screen, (60, 60, 70), to_screen(left_pivot), (arm_l + forearm_l) * SCALE, 1)
    pygame.draw.circle(screen, (60, 60, 70), to_screen(right_pivot), (arm_l + forearm_l) * SCALE, 1)
    pygame.draw.circle(screen, (60, 60, 70), to_screen(left_pivot), (((arm_l - forearm_l) * SCALE) if arm_l >= forearm_l else ((forearm_l - arm_l) * SCALE)), 1)
    pygame.draw.circle(screen, (60, 60, 70), to_screen(right_pivot), (((arm_l - forearm_l) * SCALE) if arm_l >= forearm_l else ((forearm_l - arm_l) * SCALE)), 1)
    # Reach Box | Currently hard coded in but it would be better if it changed dynamically with the size of the arms and returned the size of the draw box so you know how big it would be in the real world.
    pygame.draw.polygon(screen, (60, 60, 70), [to_screen(c) for c in reach_box_corners], 1)
    # Reach Verification Targets
    left_target_color = "limegreen" if left_point_reachable else "crimson"
    right_target_color = "limegreen" if right_point_reachable else "crimson"
    pygame.draw.circle(screen, left_target_color, to_screen(target), 10, 2)
    pygame.draw.circle(screen, right_target_color, to_screen(target), 15, 2)

    # == Drawing Lines ==
    for line in line_point_storage:
        pygame.draw.lines(screen, (255, 255, 255), False, line, 1)

    # Arm Sketch and pivot circle (Both first link pivot and second link pivot point)
    left_arm_tip = draw_link(left_pivot, left_arm_angle, "orange", arm_l, arm_corners) # First link and second pivot point
    left_forearm_tip = draw_link(left_arm_tip, (left_arm_angle - left_forearm_angle) + math.radians(180), "skyblue", forearm_l, forearm_corners) # Forearm link and third pivot point

    right_arm_tip = draw_link(right_pivot, right_arm_angle, "orange", arm_l, arm_corners)
    right_forearm_tip = draw_link(right_arm_tip, (right_arm_angle - right_forearm_angle) + math.radians(180), "skyblue", forearm_l, forearm_corners)

    # Hand Verification Color
    hand_color = "limegreen" if is_reachable(hand_target) == True else "crimson"
    # Left Pivot Points
    pygame.draw.circle(screen, "orange", to_screen(left_pivot), 12.5) # First Pivot
    pygame.draw.circle(screen, "white", to_screen(left_pivot), 5)
    pygame.draw.circle(screen, "skyblue", to_screen(left_arm_tip), 12.5) # Second Pivot
    pygame.draw.circle(screen, "white", to_screen(left_arm_tip), 5)
    pygame.draw.circle(screen, hand_color, to_screen(left_forearm_tip), 12.5)
    pygame.draw.circle(screen, "white", to_screen(left_forearm_tip), 5)
    # Right Pivot Points
    pygame.draw.circle(screen, "orange", to_screen(right_pivot), 12.5) # First Pivot
    pygame.draw.circle(screen, "white", to_screen(right_pivot), 5)
    pygame.draw.circle(screen, "skyblue", to_screen(right_arm_tip), 12.5) # Second Pivot
    pygame.draw.circle(screen, "white", to_screen(right_arm_tip), 5)
    pygame.draw.circle(screen, hand_color, to_screen(right_forearm_tip), 12.5)
    pygame.draw.circle(screen, "white", to_screen(right_forearm_tip), 5)

    # == HUD ==
    gap = (left_forearm_tip - right_forearm_tip).length() # Tip Gap
    left_arm_angle_converted = math.degrees(left_arm_angle) # Left Arm Angle
    left_forearm_angle_converted = math.degrees(left_arm_angle + left_forearm_angle) # Left Forearm Angle
    right_arm_angle_converted = math.degrees(right_arm_angle) # Right Arm Angle
    right_forearm_angle_converted = math.degrees(right_arm_angle + right_forearm_angle) # Right Forearm Angle
    click_point = target
    # Actual lines of text for HUD
    text_lines.append(f"Tip Gap: {gap:.2f} mm")
    text_lines.append(f"Left Arm Angle: {left_arm_angle_converted:.2f} ° | Left Forearm Angle: {left_forearm_angle_converted:.2f} °")
    text_lines.append(f"Right Arm Angle: {right_arm_angle_converted:.2f} ° | Right Forearm Angle: {right_forearm_angle_converted:.2f} °")
    text_lines.append(f"Target Point: X: {click_point.x} Y: {click_point.y}")
    text_lines.append(f"Start Up Sequnece {"Active" if startup else "Complete"}")
    #text_lines.append(f"Draw Points Stored: {len(line_point_storage)}")

    # Display HUD
    y = 10 # Text Line Locations
    for text in text_lines:
        surface = font.render(text, True, (200, 200, 210)) # Creating Image
        screen.blit(surface, (10, y)) # Display Image
        y += 20 # Update Where the next line of text goes
    text_lines = [] # Reset The Text Line Storage Box so they don't stack on top of each other

    # Display Buttons and Widgets
    pygame_widgets.update(events)

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
