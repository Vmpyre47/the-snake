
"""Игра «Змейка» с препятствиями и экраном завершения игры.

Добавлены авторские звуковые эффекты поедания яблока и поражения.
Звуки созданы с помощью Moog Grandmother и синтезаторов Arturia.
"""

from random import choice, randint

import pygame as pg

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
DIRECTIONS = (UP, DOWN, LEFT, RIGHT)

# Допустимые изменения направления движения.
DIRECTION_BY_KEY = {
    (pg.K_UP, UP): UP,
    (pg.K_UP, LEFT): UP,
    (pg.K_UP, RIGHT): UP,
    (pg.K_DOWN, DOWN): DOWN,
    (pg.K_DOWN, LEFT): DOWN,
    (pg.K_DOWN, RIGHT): DOWN,
    (pg.K_LEFT, LEFT): LEFT,
    (pg.K_LEFT, UP): LEFT,
    (pg.K_LEFT, DOWN): LEFT,
    (pg.K_RIGHT, RIGHT): RIGHT,
    (pg.K_RIGHT, UP): RIGHT,
    (pg.K_RIGHT, DOWN): RIGHT,
}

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

# Настройки звука.
APPLE_SOUND_PATH = 'sounds/apple_pickup.wav'
DEATH_SOUND_PATH = 'sounds/death.wav'
APPLE_SOUND_VOLUME = 0.7
DEATH_SOUND_VOLUME = 0.8

# Настройка игрового окна.
screen = pg.display.set_mode(
    (SCREEN_WIDTH, SCREEN_HEIGHT), 0, 32
)

pg.display.set_caption('Змейка')
clock = pg.time.Clock()


def get_free_positions(occupied):
    """Возвращает список свободных клеток игрового поля."""
    free_positions = []

    for column_index in range(GRID_WIDTH):
        for row_index in range(GRID_HEIGHT):
            position = (
                column_index * GRID_SIZE,
                row_index * GRID_SIZE
            )

            if position not in occupied:
                free_positions.append(position)

    return free_positions


class GameObject:
    """Базовый класс для игровых объектов."""

    def __init__(self, body_color=None):
        """Инициализирует общие атрибуты объекта."""
        self.position = (
            SCREEN_WIDTH // 2,
            SCREEN_HEIGHT // 2
        )
        self.body_color = body_color

    def draw(self):
        """Отрисовывает игровой объект."""
        raise NotImplementedError(
            'Метод draw() должен быть переопределён.'
        )

    def draw_cell(self, position):
        """Отрисовывает одну клетку игрового объекта."""
        rect = pg.Rect(position, (GRID_SIZE, GRID_SIZE))
        pg.draw.rect(screen, self.body_color, rect)
        pg.draw.rect(screen, BORDER_COLOR, rect, 1)


class Apple(GameObject):
    """Класс, описывающий яблоко."""

    def __init__(self, occupied=(), body_color=APPLE_COLOR):
        """Создаёт яблоко в свободной клетке."""
        super().__init__(body_color)
        self.randomize_position(occupied)

    def randomize_position(self, occupied=()):
        """Устанавливает случайную свободную позицию яблока."""
        free_positions = get_free_positions(occupied)

        if not free_positions:
            return False

        self.position = free_positions[
            randint(0, len(free_positions) - 1)
        ]

        return True

    def draw(self):
        """Отрисовывает яблоко."""
        self.draw_cell(self.position)


class Stone(GameObject):
    """Класс, описывающий камень."""

    def __init__(self, position, body_color=STONE_COLOR):
        """Создаёт камень в указанной клетке."""
        super().__init__(body_color)
        self.position = position

    def draw(self):
        """Отрисовывает камень."""
        self.draw_cell(self.position)


class Snake(GameObject):
    """Класс, описывающий змейку."""

    def __init__(self, body_color=SNAKE_COLOR):
        """Инициализирует начальное состояние змейки."""
        super().__init__(body_color)
        self.reset(RIGHT)

    def get_head_position(self):
        """Возвращает координаты головы змейки."""
        return self.positions[0]

    def update_direction(self, next_direction=None):
        """Обновляет направление движения змейки."""
        if next_direction is not None:
            self.direction = next_direction

    def move(self):
        """Перемещает змейку на одну клетку."""
        head_x, head_y = self.get_head_position()
        dx, dy = self.direction

        new_x = (head_x + dx * GRID_SIZE) % SCREEN_WIDTH
        new_y = (head_y + dy * GRID_SIZE) % SCREEN_HEIGHT

        self.positions.insert(0, (new_x, new_y))

        if len(self.positions) > self.length:
            self.last = self.positions.pop()
        else:
            self.last = None

    def grow(self):
        """Увеличивает длину змейки после поедания яблока."""
        self.length += 1

        if self.last is not None:
            self.positions.append(self.last)
            self.last = None

    def draw(self):
        """Отрисовывает голову змейки и очищает старый хвост."""
        if self.last is not None:
            last_rect = pg.Rect(
                self.last, (GRID_SIZE, GRID_SIZE)
            )

            pg.draw.rect(
                screen, BOARD_BACKGROUND_COLOR, last_rect
            )

        self.draw_cell(self.get_head_position())

    def reset(self, direction=None):
        """Возвращает змейку в начальное состояние."""
        self.length = 1

        self.position = (
            SCREEN_WIDTH // 2,
            SCREEN_HEIGHT // 2
        )

        self.positions = [self.position]
        self.last = None

        if direction is None:
            self.direction = choice(DIRECTIONS)
        else:
            self.direction = direction


def create_stones(snake):
    """Создаёт камни в случайных свободных клетках."""
    stones = []

    head_x, head_y = snake.get_head_position()

    # Не размещаем камни рядом с начальной позицией змейки.
    occupied = (
        (head_x, head_y),
        (head_x + GRID_SIZE, head_y),
        (head_x - GRID_SIZE, head_y),
        (head_x, head_y + GRID_SIZE),
        (head_x, head_y - GRID_SIZE)
    )

    free_positions = get_free_positions(occupied)

    for _ in range(STONE_COUNT):
        position = choice(free_positions)
        stones.append(Stone(position))
        free_positions.remove(position)

    return stones


def create_round(snake):
    """Создаёт камни и яблоко для новой партии."""
    stones = create_stones(snake)

    stone_positions = [
        stone.position for stone in stones
    ]

    return Apple(snake.positions + stone_positions), stones


def quit_game():
    """Корректно завершает работу игры."""
    pg.quit()
    print('Игра завершена пользователем.')
    raise SystemExit(0)


def handle_keys(game_object):
    """Обрабатывает действия пользователя и возвращает направление."""
    next_direction = game_object.direction

    for event in pg.event.get():
        if event.type == pg.QUIT:
            quit_game()

        elif event.type == pg.KEYDOWN:
            if event.key == pg.K_ESCAPE:
                quit_game()

            next_direction = DIRECTION_BY_KEY.get(
                (event.key, game_object.direction),
                next_direction
            )

    return next_direction


def draw_text(text, size, color, vertical_position):
    """Выводит текст по центру экрана."""
    font = pg.font.Font(None, size)
    text_surface = font.render(text, True, color)

    text_rect = text_surface.get_rect(
        center=(SCREEN_WIDTH // 2, vertical_position)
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

    pg.display.update()

    while True:
        clock.tick(SPEED)

        for event in pg.event.get():
            if event.type == pg.QUIT:
                quit_game()

            elif event.type == pg.KEYDOWN:
                if event.key == pg.K_r:
                    return

                elif event.key == pg.K_ESCAPE:
                    quit_game()


def load_sound(path, volume):
    """Загружает отдельный звуковой эффект."""
    try:
        sound = pg.mixer.Sound(path)
    except (pg.error, OSError):
        return None

    sound.set_volume(volume)

    return sound


def load_sounds():
    """Загружает звуки при наличии аудиоустройства."""
    if not pg.mixer.get_init():
        try:
            pg.mixer.init()
        except (pg.error, OSError):
            return None, None

    return (
        load_sound(APPLE_SOUND_PATH, APPLE_SOUND_VOLUME),
        load_sound(DEATH_SOUND_PATH, DEATH_SOUND_VOLUME)
    )


def play_sound(sound):
    """Воспроизводит звук, если он доступен."""
    if sound is not None:
        sound.play()


def stop_sound(sound):
    """Останавливает воспроизведение звука."""
    if sound is not None:
        sound.stop()


def draw_game(snake, apple, stones):
    """Отрисовывает игровые объекты и обновляет экран."""
    snake.draw()
    apple.draw()

    for stone in stones:
        stone.draw()

    pg.display.update()


def restart_round(snake):
    """Сбрасывает змейку и подготавливает новую партию."""
    snake.reset()
    screen.fill(BOARD_BACKGROUND_COLOR)

    apple, stones = create_round(snake)
    draw_game(snake, apple, stones)

    return apple, stones


def main():
    """Запускает основной игровой цикл."""
    pg.mixer.pre_init(44100, -16, 2, 256)
    pg.init()

    # Загружаем авторские звуковые эффекты.
    apple_pickup, death = load_sounds()

    snake = Snake()
    apple, stones = create_round(snake)

    screen.fill(BOARD_BACKGROUND_COLOR)
    draw_game(snake, apple, stones)

    while True:
        clock.tick(SPEED)

        snake.update_direction(handle_keys(snake))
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

            # Останавливаем звук смерти перед новой партией.
            stop_sound(death)

            apple, stones = restart_round(snake)

            continue

        # Проверяем поедание яблока и воспроизводим звук.
        if head_position == apple.position:
            play_sound(apple_pickup)
            snake.grow()

            occupied = snake.positions + stone_positions

            # Проверяем наличие свободных клеток.
            if not apple.randomize_position(occupied):
                show_game_over(snake.length - 1, won=True)

                apple, stones = restart_round(snake)

                continue

        draw_game(snake, apple, stones)


if __name__ == '__main__':
    main()
