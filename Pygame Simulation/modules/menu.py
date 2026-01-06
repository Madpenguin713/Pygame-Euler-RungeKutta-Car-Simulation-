from modules import game
import pygame

class SetIcon():
    def __init__(self, x, y, image):
        self.image = image
        self.rect = self.image.get_rect()
        self.pos = (x, y)
        self.rect.topleft = (x, y)

    def get_pos(self):
        return self.pos

class SetButton():
    def __init__(self, x, y, text, width, height , border_radius):

        self.top_rect = pygame.Rect(x,y,width,height)
        self.border_radius = border_radius
        self.text_surf = game.button_font.render(text, True, '#FFFFFF')
        self.text_rect = self.text_surf.get_rect(center = self.top_rect.center )
        self.unpressed_color = '#475F77'
        self.pressed_color = '#D74B4B'
        self.color = self.unpressed_color
        self.pressed = False
        self.hold = False
        self.mouse_pos = pygame.mouse.get_pos()

    def check_press(self):
        mouse_pos = pygame.mouse.get_pos()
        if self.top_rect.collidepoint(mouse_pos) and pygame.mouse.get_pressed()[0]:
                self.color = self.pressed_color
                self.pressed = True
        else:
            self.color = self.unpressed_color
            if self.pressed == True:
                self.pressed = False

    def check_hold(self):

        if self.hold == True:
            self.color = self.pressed_color
        else:
            self.color = self.unpressed_color


class TextBox():
    def __init__(self, x, y, width, height, value):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.border_radius = 8
        self.rect = pygame.Rect(self.x, self.y, self.width, self.height)
        self.value = value
        self.active = False
        self.activecolor = pygame.Color('#FFFFFF')
        self.inactivecolor = pygame.Color('black')
        self.color = self.activecolor
        self.fill = pygame.Color('#475F77')



