import pygame
import cv2
import mediapipe as mp
import random
import math

# =========================
# CONFIGURAÇÃO
# =========================
WIDTH = 900
HEIGHT = 700
FPS = 60

# =========================
# PYGAMER
# =========================
pygame.init()

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("PacHand AI")

clock = pygame.time.Clock()
font = pygame.font.SysFont("Arial", 30)

# =========================
# CORES
# =========================
BLACK = (0, 0, 0)
YELLOW = (255, 255, 0)
WHITE = (255, 255, 255)
BLUE = (0, 100, 255)

# =========================
# PACMAN
# =========================
pacman_x = WIDTH // 2
pacman_y = HEIGHT // 2

pacman_radius = 30
speed = 7

direction = "RIGHT"

# =========================
# COMIDA DO PAC MAN
# =========================
foods = []

for i in range(20):
    foods.append([
        random.randint(50, WIDTH - 50),
        random.randint(50, HEIGHT - 50)
    ])

score = 0

# =========================
# MEDIAPIPE
# =========================
mp_hands = mp.solutions.hands

hands = mp_hands.Hands(
    max_num_hands=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7
)

mp_draw = mp.solutions.drawing_utils

# =========================
# WEBCAM
# =========================
cap = cv2.VideoCapture(0)

# =========================
# DRAW PACMAN
# =========================
def draw_pacman(surface, x, y, radius, direction):

    pygame.draw.circle(surface, YELLOW, (x, y), radius)

    if direction == "RIGHT":
        mouth_points = [
            (x, y),
            (x + radius, y - 15),
            (x + radius, y + 15)
        ]

    elif direction == "LEFT":
        mouth_points = [
            (x, y),
            (x - radius, y - 15),
            (x - radius, y + 15)
        ]

    elif direction == "UP":
        mouth_points = [
            (x, y),
            (x - 15, y - radius),
            (x + 15, y - radius)
        ]

    else:
        mouth_points = [
            (x, y),
            (x - 15, y + radius),
            (x + 15, y + radius)
        ]

    pygame.draw.polygon(surface, BLACK, mouth_points)
# =========================
# LOOP
# =========================
running = True

while running:

    screen.fill(BLACK)

    # =========================
    # EVENTS
    # =========================
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    # =========================
    # WEBCAM
    # =========================
    success, frame = cap.read()

    if success:

        frame = cv2.flip(frame, 1)

        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        results = hands.process(rgb)

        if results.multi_hand_landmarks:

            for hand_landmarks in results.multi_hand_landmarks:

                mp_draw.draw_landmarks(
                    frame,
                    hand_landmarks,
                    mp_hands.HAND_CONNECTIONS
                )

                # Dedo indicador
                finger = hand_landmarks.landmark[8]

                fx = finger.x
                fy = finger.y

                # COMANDOS
                if fy < 0.35:
                    direction = "UP"

                elif fy > 0.65:
                    direction = "DOWN"

                elif fx < 0.35:
                    direction = "LEFT"

                elif fx > 0.65:
                    direction = "RIGHT"

        cv2.imshow("Controle da Mao", frame)

    # =========================
    # MOVE PACMAN
    # =========================
    if direction == "UP":
        pacman_y -= speed

    elif direction == "DOWN":
        pacman_y += speed

    elif direction == "LEFT":
        pacman_x -= speed

    elif direction == "RIGHT":
        pacman_x += speed

    # LIMITES
    if pacman_x < 0:
        pacman_x = WIDTH

    if pacman_x > WIDTH:
        pacman_x = 0

    if pacman_y < 0:
        pacman_y = HEIGHT

    if pacman_y > HEIGHT:
        pacman_y = 0

    # =========================
    # FOOD
    # =========================
    for food in foods[:]:

        pygame.draw.circle(
            screen,
            WHITE,
            (food[0], food[1]),
            7
        )

        distance = math.hypot(
            pacman_x - food[0],
            pacman_y - food[1]
        )

        if distance < pacman_radius:
            foods.remove(food)
            score += 1

            foods.append([
                random.randint(50, WIDTH - 50),
                random.randint(50, HEIGHT - 50)
            ])

    # =========================
    # DRAW PACMAN
    # =========================
    draw_pacman(
        screen,
        pacman_x,
        pacman_y,
        pacman_radius,
        direction
    )

    # =========================
    # SCORE
    # =========================
    score_text = font.render(
        f"Score: {score}",
        True,
        BLUE
    )

    screen.blit(score_text, (20, 20))

    # =========================
    # UPDATE
    # =========================
    pygame.display.update()

    if cv2.waitKey(1) & 0xFF == ord("q"):
        running = False

    clock.tick(FPS)

cap.release()
cv2.destroyAllWindows()
pygame.quit()
