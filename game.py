import random

COLUMNS, ROWS = 24, 18
DIRECTIONS = {"Left": (-1, 0), "Right": (1, 0), "Up": (0, -1), "Down": (0, 1)}


class SnakeGame:
    def __init__(self):
        self.body = [(12, 9), (11, 9), (10, 9)]
        self.direction = (1, 0)
        self.next_direction = self.direction
        self.score = 0
        self.state = "ready"
        self.food = self.place_food()

    def place_food(self):
        occupied = set(self.body)
        free = [(x, y) for y in range(ROWS) for x in range(COLUMNS)
                if (x, y) not in occupied]
        return random.choice(free) if free else None

    def turn(self, key):
        dx, dy = DIRECTIONS[key]
        if self.state == "playing" and (dx, dy) != (-self.direction[0], -self.direction[1]):
            self.next_direction = (dx, dy)

    def step(self):
        if self.state != "playing":
            return
        self.direction = self.next_direction
        x, y = self.body[0]
        dx, dy = self.direction
        head = (x + dx, y + dy)
        eating = head == self.food
        occupied = self.body if eating else self.body[:-1]
        if not (0 <= head[0] < COLUMNS and 0 <= head[1] < ROWS) or head in occupied:
            self.state = "lost"
            return
        self.body.insert(0, head)
        if eating:
            self.score += 1
            self.food = self.place_food()
            if self.food is None:
                self.state = "won"
        else:
            self.body.pop()
