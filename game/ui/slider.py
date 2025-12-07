import pygame

class Slider:
    def __init__(self, x, y, w, name, min_value, max_value, start_value):
        self.rect = pygame.Rect(x, y, w, 20)
        self.name = name
        self.min = min_value
        self.max = max_value
        self.value = start_value
        self.handle_x = x + int((start_value - min_value)/(max_value-min_value)*w)
        self.dragging = False
        self.font = pygame.font.SysFont("Courier New", 18)

    def handle_events(self, events):
        for ev in events:
            if ev.type == pygame.MOUSEBUTTONDOWN:
                if self.rect.collidepoint(ev.pos):
                    self.dragging = True
            elif ev.type == pygame.MOUSEBUTTONUP:
                self.dragging = False
            elif ev.type == pygame.MOUSEMOTION:
                if self.dragging:
                    self.handle_x = max(self.rect.x, min(ev.pos[0], self.rect.x+self.rect.width))
                    t = (self.handle_x - self.rect.x)/self.rect.width
                    self.value = self.min + t*(self.max-self.min)

    def draw(self, screen):
        # bar
        pygame.draw.rect(screen, (120,120,120), self.rect)
        # handle
        pygame.draw.circle(screen, (255,255,255), (self.handle_x, self.rect.y+10), 8)
        # label
        text = f"{self.name}: {self.value:.2f}"
        label = self.font.render(text, True, (240,240,240))
        screen.blit(label, (self.rect.x, self.rect.y - 22))
