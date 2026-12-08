
"""Игра «Змейка» с препятствиями и экраном завершения игры.

Добавлены авторские звуковые эффекты поедания яблока и поражения.
Звуки созданы с помощью Moog Grandmother и синтезаторов Arturia.
"""

from random import choice, randint

import pygame

# Размеры игрового поля.
SCREEN_WIDTH, SCREEN_HEIGHT = 640, 480
GRID_SIZE = 20
GRID_WIDTH = SCREEN_WIDTH // GRID_SIZE
GRID_HEIGHT = SCREEN_HEIGHT // GRID_SIZE

# Направления движения.
UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)

# Цвета (использовал GPT для подбора цветов).
BOARD_BACKGROUND_COLOR = (0, 0, 0)
BORDER_COLOR = (93, 216, 228)
APPLE_COLOR = (255, 0, 0)
SNAKE_COLOR = (0, 255, 0)
STONE_COLOR = (128, 128, 128)
TEXT_COLOR = (255, 255, 255)

# Настройки игры.
SPEED = 20
STONE_COUNT = 8

# Настройка игрового окна.
screen = pygame.display.set_mode(
    (SCREEN_WIDTH, SCREEN_HEIGHT), 0, 32
)

pygame.display.set_caption('Змейка')
clock = pygame.time.Clock()


def get_free_positions(occupied):
    """Возвращает список свободных клеток игрового поля."""
    free_positions = []

    for x in range(GRID_WIDTH):
        for y in range(GRID_HEIGHT):
            position = (x * GRID_SIZE, y * GRID_SIZE)

            if position not in occupied:
                free_positions.append(position)

    return free_positions


class GameObject:
    """Базовый класс для игровых объектов."""

    def __init__(self):
        """Инициализирует общие атрибуты объекта."""
        self.position = (
            SCREEN_WIDTH // 2,
            SCREEN_HEIGHT // 2
        )
        self.body_color = None

    def draw(self):
        """Отрисовывает игровой объект."""
        pass

    def draw_cell(self, position):
        """Отрисовывает одну клетку игрового объекта."""
        rect = pygame.Rect(position, (GRID_SIZE, GRID_SIZE))
        pygame.draw.rect(screen, self.body_color, rect)
        pygame.draw.rect(screen, BORDER_COLOR, rect, 1)


class Apple(GameObject):
    """Класс, описывающий яблоко."""

    def __init__(self, occupied=()):
        """Создаёт яблоко в свободной клетке."""
        super().__init__()
        self.body_color = APPLE_COLOR
        self.randomize_position(occupied)

    def randomize_position(self, occupied=()):
        """Устанавливает случайную свободную позицию яблока."""
        free_positions = get_free_positions(occupied)

        if not free_positions:
            return False

        index = randint(0, len(free_positions) - 1)
        self.position = free_positions[index]

        return True

    def draw(self):
        """Отрисовывает яблоко."""
        self.draw_cell(self.position)


class Stone(GameObject):
    """Класс, описывающий камень."""

    def __init__(self, position):
        """Создаёт камень в указанной клетке."""
        super().__init__()
        self.position = position
        self.body_color = STONE_COLOR

    def draw(self):
        """Отрисовывает камень."""
        self.draw_cell(self.position)


class Snake(GameObject):
    """Класс, описывающий змейку."""

    def __init__(self):
        """Инициализирует начальное состояние змейки."""
        super().__init__()
        self.length = 1
        self.positions = [self.position]
        self.direction = RIGHT
        self.next_direction = None
        self.body_color = SNAKE_COLOR
        self.last = None

    def get_head_position(self):
        """Возвращает координаты головы змейки."""
        return self.positions[0]

    def update_direction(self):
        """Обновляет направление движения."""
        if self.next_direction:
            self.direction = self.next_direction
            self.next_direction = None

    def move(self):
        """Перемещает змейку на одну клетку."""
        head_x, head_y = self.get_head_position()
        dx, dy = self.direction

        new_x = (head_x + dx * GRID_SIZE) % SCREEN_WIDTH
        new_y = (head_y + dy * GRID_SIZE) % SCREEN_HEIGHT

        new_head = (new_x, new_y)

        self.positions.insert(0, new_head)
        self.last = None

        if len(self.positions) > self.length:
            self.last = self.positions.pop()

    def draw(self):
        """Отрисовывает все сегменты змейки."""
        if self.last is not None:
            last_rect = pygame.Rect(
                self.last, (GRID_SIZE, GRID_SIZE)
            )

            pygame.draw.rect(
                screen, BOARD_BACKGROUND_COLOR, last_rect
            )

        for position in self.positions:
            self.draw_cell(position)

    def reset(self):
        """Возвращает змейку в начальное состояние."""
        self.length = 1
        self.positions = [self.position]
        self.direction = choice([UP, DOWN, LEFT, RIGHT])
        self.next_direction = None
        self.last = None


def create_stones(snake):
    """Создаёт камни в случайных свободных клетках."""
    stones = []

    x, y = snake.get_head_position()

    # Не размещаем камни рядом с начальной позицией змейки.
    occupied = [
        (x, y),
        (x + GRID_SIZE, y),
        (x - GRID_SIZE, y),
        (x, y + GRID_SIZE),
        (x, y - GRID_SIZE)
    ]

    free_positions = get_free_positions(occupied)

    for _ in range(STONE_COUNT):
        position = choice(free_positions)

        stone = Stone(position)
        stones.append(stone)

        free_positions.remove(position)

    return stones


def create_round(snake):
    """Создаёт камни и яблоко для новой партии."""
    stones = create_stones(snake)

    stone_positions = [
        stone.position for stone in stones
    ]

    apple = Apple(snake.positions + stone_positions)

    return apple, stones


def handle_keys(game_object):
    """Обрабатывает действия пользователя."""
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            raise SystemExit

        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_UP and game_object.direction != DOWN:
                game_object.next_direction = UP

            elif event.key == pygame.K_DOWN and game_object.direction != UP:
                game_object.next_direction = DOWN

            elif event.key == pygame.K_LEFT and game_object.direction != RIGHT:
                game_object.next_direction = LEFT

            elif event.key == pygame.K_RIGHT and game_object.direction != LEFT:
                game_object.next_direction = RIGHT

            elif event.key == pygame.K_ESCAPE:
                pygame.quit()
                raise SystemExit


def draw_text(text, size, color, y):
    """Выводит текст по центру экрана."""
    font = pygame.font.Font(None, size)
    text_surface = font.render(text, True, color)

    text_rect = text_surface.get_rect(
        center=(SCREEN_WIDTH // 2, y)
    )

    screen.blit(text_surface, text_rect)


def show_game_over(score, won=False):
    """Отображает результат игры и ожидает перезапуска."""
    screen.fill(BOARD_BACKGROUND_COLOR)

    if won:
        draw_text('Ура победа!', 80, SNAKE_COLOR, 150)
    else:
        draw_text('Проиграли', 80, APPLE_COLOR, 150)

    draw_text(f'Очки: {score}', 48, TEXT_COLOR, 230)
    draw_text('R - Рестарт', 32, TEXT_COLOR, 320)
    draw_text('ESC - Выход', 32, TEXT_COLOR, 360)

    pygame.display.update()

    while True:
        clock.tick(SPEED)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                raise SystemExit

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r:
                    return

                elif event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    raise SystemExit


def load_sounds():
    """Загружает авторские звуки при наличии аудиоустройства."""
    try:
        if not pygame.mixer.get_init():
            pygame.mixer.init()

        apple_pickup = pygame.mixer.Sound('sounds/apple_pickup.wav')
        death = pygame.mixer.Sound('sounds/death.wav')

        apple_pickup.set_volume(0.7)
        death.set_volume(0.8)

        return apple_pickup, death

    except (pygame.error, OSError):
        # Если звук недоступен, игра работает без него.
        return None, None


def play_sound(sound):
    """Воспроизводит звук, если он доступен."""
    if sound is not None:
        sound.play()


def main():
    """Запускает основной игровой цикл."""
    pygame.mixer.pre_init(44100, -16, 2, 256)
    pygame.init()

    # Загружаем авторские звуковые эффекты.
    apple_pickup, death = load_sounds()

    snake = Snake()
    apple, stones = create_round(snake)

    screen.fill(BOARD_BACKGROUND_COLOR)

    while True:
        clock.tick(SPEED)

        handle_keys(snake)
        snake.update_direction()
        snake.move()

        head_position = snake.get_head_position()

        stone_positions = [
            stone.position for stone in stones
        ]

        # Проверяем столкновение с телом или камнем.
        if (
            head_position in snake.positions[1:]
            or head_position in stone_positions
        ):
            play_sound(death)
            show_game_over(snake.length - 1)

            snake.reset()
            apple, stones = create_round(snake)
            screen.fill(BOARD_BACKGROUND_COLOR)

            continue

        # Проверяем поедание яблока и воспроизводим звук.
        if head_position == apple.position:
            play_sound(apple_pickup)
            snake.length += 1

            occupied = snake.positions + stone_positions

            # Если свободных клеток больше нет, игрок победил.
            if not apple.randomize_position(occupied):
                show_game_over(snake.length - 1, won=True)

                snake.reset()
                apple, stones = create_round(snake)
                screen.fill(BOARD_BACKGROUND_COLOR)

                continue

        # Отрисовываем игровые объекты.
        snake.draw()
        apple.draw()

        for stone in stones:
            stone.draw()

        pygame.display.update()


if __name__ == '__main__':
    main()
