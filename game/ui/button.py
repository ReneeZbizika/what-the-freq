import pygame

class Button:
    def __init__(self, x, y, w, h, text, callback, fontsize=24):
        self.rect = pygame.Rect(x, y, w, h)
        self.text = text
        self.callback = callback
        self.font = pygame.font.SysFont("Courier New", fontsize)

    def handle_events(self, events):
        for ev in events:
            if ev.type == pygame.MOUSEBUTTONDOWN:
                if self.rect.collidepoint(ev.pos):
                    self.callback()

    def draw(self, screen):
        pygame.draw.rect(screen, (80, 80, 80), self.rect)
        label = self.font.render(self.text, True, (255,255,255))
        screen.blit(label, (self.rect.x + 10, self.rect.y + 5))
