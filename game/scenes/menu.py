import pygame
from game.ui.button import Button
from game.scenes.simulator import SimulatorScene

class MenuScene:
    def __init__(self, app):
        self.app = app
        self.font = pygame.font.SysFont("Courier New", 32)

        # Buttons
        self.start_button = Button(400, 400, 200, 60, "Start Simulator",
                                   self.start_simulator)

    def start_simulator(self):
        self.app.change_scene(SimulatorScene(self.app))

    def update(self, events):
        self.start_button.handle_events(events)

    def draw(self, screen):
        screen.fill((20, 20, 20))
        title = self.font.render("Acoustic Environment Explorer", True, (240,240,240))
        screen.blit(title, (250, 200))
        self.start_button.draw(screen)
