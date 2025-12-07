import pygame

class Dropdown:
    def __init__(self, x, y, w, h, options):
        self.rect = pygame.Rect(x, y, w, h)
        self.options = options
        self.selected = options[0]
        self.open = False
        self.font = pygame.font.SysFont("Courier New", 22)

    def get_value(self):
        return self.selected

    def handle_events(self, events):
        mouse_pos = pygame.mouse.get_pos()

        for ev in events:
            if ev.type == pygame.MOUSEBUTTONDOWN:
                # Click main box toggles menu
                if self.rect.collidepoint(ev.pos):
                    self.open = not self.open
                else:
                    # Click outside closes dropdown
                    if self.open:
                        clicked_option = False
                        for i, opt in enumerate(self.options):
                            opt_rect = pygame.Rect(
                                self.rect.x, 
                                self.rect.y + (i+1)*self.rect.height,
                                self.rect.width, 
                                self.rect.height
                            )
                            if opt_rect.collidepoint(ev.pos):
                                self.selected = opt
                                clicked_option = True

                        self.open = False   # close dropdown no matter what

    def draw(self, screen):
        # Draw main box
        pygame.draw.rect(screen, (100,100,100), self.rect)
        label = self.font.render(self.selected, True, (255,255,255))
        screen.blit(label, (self.rect.x+5, self.rect.y+5))

        # Draw dropdown options
        if self.open:
            # options box background
            total_height = len(self.options) * self.rect.height
            bg_rect = pygame.Rect(self.rect.x, self.rect.y + self.rect.height,
                                  self.rect.width, total_height)
            pygame.draw.rect(screen, (60,60,60), bg_rect)

            # draw each option
            for i, opt in enumerate(self.options):
                opt_rect = pygame.Rect(self.rect.x, self.rect.y + (i+1)*self.rect.height,
                                       self.rect.width, self.rect.height)

                pygame.draw.rect(screen, (80,80,80), opt_rect)
                opt_label = self.font.render(opt, True, (255,255,255))
                screen.blit(opt_label, (opt_rect.x+5, opt_rect.y+5))


# import pygame

# class Dropdown:
#     def __init__(self, x, y, w, h, options):
#         self.rect = pygame.Rect(x, y, w, h)
#         self.options = options
#         self.selected = options[0]
#         self.open = False
#         self.font = pygame.font.SysFont("Arial", 22)

#     def get_value(self):
#         return self.selected

#     def handle_events(self, events):
#         for ev in events:
#             if ev.type == pygame.MOUSEBUTTONDOWN:
#                 if self.rect.collidepoint(ev.pos):
#                     self.open = not self.open
#                 elif self.open:
#                     # check if clicking on option
#                     for i, opt in enumerate(self.options):
#                         opt_rect = pygame.Rect(self.rect.x, self.rect.y + (i+1)*self.rect.height,
#                                                self.rect.width, self.rect.height)
#                         if opt_rect.collidepoint(ev.pos):
#                             self.selected = opt
#                             self.open = False

#     def draw(self, screen):
#         pygame.draw.rect(screen, (100,100,100), self.rect)
#         label = self.font.render(self.selected, True, (255,255,255))
#         screen.blit(label, (self.rect.x+5, self.rect.y+5))

#         if self.open:
#             for i, opt in enumerate(self.options):
#                 opt_rect = pygame.Rect(self.rect.x, self.rect.y + (i+1)*self.rect.height,
#                                        self.rect.width, self.rect.height)
#                 pygame.draw.rect(screen, (80,80,80), opt_rect)
#                 opt_label = self.font.render(opt, True, (255,255,255))
#                 screen.blit(opt_label, (opt_rect.x+5, opt_rect.y+5))
