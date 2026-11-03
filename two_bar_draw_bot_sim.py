import pygame
import math

pygame.init()
screen = pygame.display.set_mode((1200, 1000))
clock = pygame.time.Clock()

DT = 1/60

SCALE = 200
ORIGIN = (screen.get_width() / 2, screen.get_height() / 2)

# The function that takes in real world coordinates and returns the pygame pixle values
def to_screen(p):
    return (ORIGIN[0] + p[0] * SCALE, ORIGIN[1] - p[1] * SCALE)

# The function that takes in pixle coordinates and returns real world coordinates
def to_world(px, py):
    return pygame.Vector2((px - ORIGIN[0]) / SCALE, (ORIGIN[1] - py) / SCALE)

# Rectangle Stuff
V = pygame.Vector2

L, H = 0.6, 0.1 # These the the Length and Height/Thickness of the rectangle

# Corners of the rectangle and the pivot point it will pivot around
corners = [
    V(0, -H/2),
    V(L, -H/2),
    V(L, H/2),
    V(0, H/2)
]

pivot = V(0,0)

angle = 0.5 # This is the rotation angle of the first link in Radians
angle2 = 0.5 # Second link rotation angle
target = V((0.6, 0.4))

TURN_RATE = 2.0 # This is how many radians it will turn per second
MOVE_RATE = 1.0 # This is how many meters ther link will move per second

ELBOW_SIGN = 1 # This determines the direction of the elbow, 1 or -1
hand_target = target.copy()
HAND_SPEED = 0.8

# Function for drawing the first link and returning the next pivot point on it
def draw_link(pivot, angle, color):
    world_points = [pivot + c.rotate_rad(angle) for c in corners] # Rotates all the points of the rectangle and updates it witht he inital pivot point
    pygame.draw.polygon(screen, color, [to_screen(p) for p in world_points])
    # The next pivot point is going to be on the end of the first link (L)
    tip = pivot + V(L, 0).rotate_rad(angle)
    return tip

running = True
while running:
    # Step 1: The look step
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.MOUSEBUTTONDOWN:
            target = to_world(*event.pos)

    # Step 2: The thinking math stage
    dist = (target - pivot).length() # Figures our how far the target is from the base/main pivot point
    reachable = dist <= 2 * L # Returns a True or False if the clicked point is even reachable

    # Inverse Kinematics

    step = target - hand_target
    if step.length() > HAND_SPEED * DT:
        hand_target += step.normalize() * HAND_SPEED * DT
    else:
        hand_target = target.copy()

    d = hand_target - pivot
    reach_dist = min(d.length(), 2 * L)

    c2 = (reach_dist**2 - 2 * L**2) / (2 * L**2)
    c2 = max(-1.0, min(1.0, c2))
    angle2 = ELBOW_SIGN * math.acos(c2)
    angle = math.atan2(d.y, d.x) - math.atan2(L * math.sin(angle2), L + L * math.cos(angle2))

    # keys = pygame.key.get_pressed()
    # angle += (keys[pygame.K_UP] - keys[pygame.K_DOWN]) * TURN_RATE * DT
    # angle2 += (keys[pygame.K_LEFT] - keys[pygame.K_RIGHT]) * TURN_RATE * DT

    # Step 3: The drawing step
    screen.fill("black")
    # Reach limit circle
    pygame.draw.circle(screen, (60, 60, 70), to_screen(pivot), 2 * L * SCALE, 1)
    target_color = "limegreen" if reachable else "crimson"
    pygame.draw.circle(screen, target_color, to_screen(target), 10, 2)

    # Arm Sketch and pivot circle (Both first link pivot and second link pivot point)
    tip1 = draw_link(pivot, angle, "orange") # First link and second pivot point
    tip2 = draw_link(tip1, angle + angle2, "skyblue") # Second link and third picvot point
    pygame.draw.circle(screen, "white", to_screen(pivot), 6) # First Pivot
    pygame.draw.circle(screen, "white", to_screen(tip1), 6) # Second Pivot
    pygame.draw.circle(screen, "red", to_screen(tip2), 6)

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
