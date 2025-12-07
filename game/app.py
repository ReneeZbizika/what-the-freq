import pygame
from game.scenes.menu import MenuScene

class AcousticGame:
    def __init__(self, width=1000, height=700):
        pygame.init()
        pygame.display.set_caption("Acoustic Environment Explorer")

        self.width = width
        self.height = height
        self.screen = pygame.display.set_mode((width, height))

        self.clock = pygame.time.Clock()
        self.scene = MenuScene(self)

        self.running = True

    def change_scene(self, new_scene):
        self.scene = new_scene

    def run(self):
        while self.running:
            dt = self.clock.tick(60)

            # Event handling
            events = pygame.event.get()
            for event in events:
                if event.type == pygame.QUIT:
                    self.running = False

            # Update & draw
            self.scene.update(events)
            self.scene.draw(self.screen)

            pygame.display.flip()

        pygame.quit()
