import pygame
import sys

from game.scenes.menu import MenuScene

class App:
    def __init__(self, width=800, height=600):
        pygame.init()
        pygame.mixer.init()

        self.width = width
        self.height = height
        self.screen = pygame.display.set_mode((width, height))
        pygame.display.set_caption("Acoustic Environment Explorer")

        self.clock = pygame.time.Clock()

        # Active scene
        self.scene = MenuScene(self)

    def change_scene(self, new_scene):
        """Called by scenes to switch screens."""
        self.scene = new_scene

    def run(self):
        """Main game loop."""
        running = True
        while running:
            dt = self.clock.tick(60) / 1000.0  # not used yet, but keeps framerate stable
            events = pygame.event.get()

            # Handle quit event
            for e in events:
                if e.type == pygame.QUIT:
                    running = False

            # Update the current scene
            self.scene.update(events)

            # Draw the current scene
            self.scene.draw(self.screen)

            pygame.display.flip()

        pygame.quit()
        sys.exit()


if __name__ == "__main__":
    app = App(900, 650)
    app.run()
