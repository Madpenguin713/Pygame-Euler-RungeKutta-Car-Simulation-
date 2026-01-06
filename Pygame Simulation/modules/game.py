import os

import pygame
from pygame.locals import *

from modules import car_model, map_model, menu
from modules.config import Config
from modules.constants import *
from collections import deque

pygame.font.init()

# Getting images
current_dir = os.path.dirname(os.path.abspath(__file__))
assets_path = os.path.join(current_dir, "../assets/")
car_image = pygame.image.load(assets_path + "default_car.png")
background_image = pygame.image.load(assets_path + "background.png")
settings_icon = pygame.image.load(assets_path + "settings.png")

# Getting Fonts
font = pygame.font.SysFont("monospace", 25)
tablefont = pygame.font.SysFont("monospace", 16)
button_font = pygame.font.SysFont("monospace", 25)


class Game:
    def __init__(self):
        """ initialize screen """
        pygame.init()
        pygame.display.set_caption("Drive-Simulation")

        # Starting Position
        global car_pos_x, car_pos_y, car_config, cell_width, cell_height
        car_pos_x = (SCREEN_WIDTH / 4) - 100
        car_pos_y = (SCREEN_HEIGHT / 2) - 100
        map_pos_x = car_pos_x
        map_pos_y = car_pos_y
        icon_pos_x = 10
        icon_pos_y = SCREEN_HEIGHT - 55
        cell_width = SCREEN_WIDTH // 4
        cell_height = (SCREEN_HEIGHT // 3) - 100
        time_len = 10

        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        self.clock = pygame.time.Clock()
        self.ticks = GAME_TICKS
        self.update_time = 0
        self.exit = False
        self.pause = True
        self.POSVEL = pygame.USEREVENT + 1
        self.time = 0

        # Create Queue for Table
        self.tim_len = deque(maxlen=time_len)
        self.pos_len = deque(maxlen=time_len)
        self.vel_len = deque(maxlen=time_len)

        car_config = Config()
        # car_config.v_long = 100
        # OR
        # car_config = Config({"v_long": 100})
        self.car = car_model.Car(car_pos_x, car_pos_y, car_config)
        self.map = map_model.Map(map_pos_x, map_pos_y)

        # Create Buttons
        self.sti = menu.SetIcon(icon_pos_x, icon_pos_y, settings_icon)
        self.sav = menu.SetButton(120, SCREEN_HEIGHT - 100, "Save", 180, 40, 0)
        self.str = menu.SetButton(SCREEN_WIDTH // 2 - 90, SCREEN_HEIGHT - 100, "Start", 180, 40, 0)
        self.res = menu.SetButton(SCREEN_WIDTH - 300, SCREEN_HEIGHT - 100, "Reset", 180, 40, 0)
        self.kut = menu.SetButton(139, SCREEN_HEIGHT - 185, "Runge-Kutta Method", 330, 40, 8)
        self.kut.hold = True
        self.eul = menu.SetButton(SCREEN_WIDTH - 489, SCREEN_HEIGHT - 185, "Euler Method", 330, 40, 8)

        self.con = {
            "m": "1712",
            "la": "1.544",
            "lb": "1.364",
            "cf": "111",
            "cr": "121",
            "v_long": "50",
            "inertia": "100",
            "delta": "0",
            "r0": "0",
            "v0": "0",
            "step_size": "0.04",
            "time_interval": "50"
        }

        self.keys = list(self.con.keys())
        self.box = []

        for i in range(4):
            for j in range(3):
                ind = i * 3 + j
                self.box.append(menu.TextBox(168 + i * cell_width // 1.5, 150 + j * cell_height, 120, 35,
                                             self.con[list(self.con.keys())[ind]]))

    @staticmethod
    def check_boundary(car_info, env):
        # Get middle of the screen
        x = SCREEN_WIDTH // 3
        y = SCREEN_HEIGHT // 2

        # Check boundaries for object(s)
        pos_valid = [True, True]
        pos_valid = env.check_boundary(pos_valid, x, y, car_info)

        return pos_valid

    @staticmethod
    def controls(car, pressed):
        if pressed[pygame.K_LEFT]:
            car.set_steer_angle(+20)
        elif pressed[pygame.K_RIGHT]:
            car.set_steer_angle(-20)
        else:
            car.set_steer_angle(0)

    def print_configs(self, config):
        print("List of Constants")
        print("m:", config.get_m())
        print("la:", config.get_la())
        print("lb:", config.get_lb())
        print("cf:", config.get_cf())
        print("cr:", config.get_cr())
        print("v_long:", config.get_v_long())
        print("v0:", config.get_v0())
        print("step_size:", config.get_step_size())
        print("time_interval:", config.get_time_interval())
        print("inertia:", config.get_inertia())
        print("delta:", config.get_delta())
        print("r0:", config.get_r0())

    def save(self):
        car_config.la = float(self.con['m'])
        car_config.la = float(self.con['la'])
        car_config.lb = float(self.con['lb'])
        car_config.cf = float(self.con['cf'])
        car_config.cr = float(self.con['cr'])
        car_config.v_long = float(self.con['v_long'])
        car_config.inertia = float(self.con['inertia'])
        car_config.delta = float(self.con['delta'])
        car_config.r0 = float(self.con['r0'])
        car_config.v0 = float(self.con['v0'])
        car_config.step_size = float(self.con['step_size'])
        car_config.time_interval = float(self.con['time_interval'])
        self.print_configs(car_config)

    def reset(self):
        self.con['m'] = 1712
        self.con['la'] = 1.544
        self.con['lb'] = 1.364
        self.con['cf'] = 111
        self.con['cr'] = 121
        self.con['v_long'] = 50
        self.con['inertia'] = 100
        self.con['delta'] = 0
        self.con['r0'] = 0
        self.con['v0'] = 0
        self.con['step_size'] = 0.04
        self.con['time_interval'] = 50

        for i, key in enumerate(self.con.keys()):
            self.box[i].value = str(self.con[key])

        self.save()

    def drawsimulation(self, car, env, sti):
        """draws the screen and objects"""
        # Draw background
        map_width = int(env.get_dim().x)
        map_height = int(env.get_dim().y)
        background_scaled = pygame.transform.scale(background_image, (map_width, map_height))
        self.screen.blit(background_scaled, env.get_pos())

        # Draw car
        car_scaled = pygame.transform.scale(car_image, (int(car.get_length()), int(car.get_width())))
        car_rotated = pygame.transform.rotate(car_scaled, car.get_orientation())
        self.screen.blit(car_rotated, (SCREEN_WIDTH // 3, SCREEN_HEIGHT // 2))

        # Draw settings icon
        self.screen.blit(sti.image, sti.rect.topleft)

        if self.eul.hold:
            mode_text = "   Euler Mode   "
        else:
            mode_text = "Runge kutta Mode"

        mode = font.render(mode_text, 1, (255, 255, 255))
        self.screen.blit(mode, (SCREEN_WIDTH // 4, 20))
        self.screen.fill('#1B2332', (680, 0, SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.draw.rect(self.screen, '#000000', (680, 0, SCREEN_WIDTH, SCREEN_HEIGHT), 5)

        labels = ["T", "P", "    V"]

        # Draws Table
        for i in range(3):
            labeldisp = tablefont.render(labels[i], 1, (255, 255, 255))
            self.screen.blit(labeldisp, (710 + i * 70, 50))

        for i in range(len(self.vel_len)):
            timedisp = tablefont.render(str(self.tim_len[i]), 1, (255, 255, 255))
            self.screen.blit(timedisp, (710, 100 + i * 50))
            posdisp = tablefont.render(self.pos_len[i], 1, (255, 255, 255))
            self.screen.blit(posdisp, (740, 100 + i * 50))
            veldisp = tablefont.render(self.vel_len[i], 1, (255, 255, 255))
            self.screen.blit(veldisp, (860, 100 + i * 50))

        pygame.display.flip()

    def drawmenu(self, save, start, reset, runge, euler, constants):

        # Draws Buttons
        pygame.draw.rect(self.screen, save.color, save.top_rect)
        self.screen.blit(save.text_surf, save.text_rect)

        pygame.draw.rect(self.screen, start.color, start.top_rect)
        self.screen.blit(start.text_surf, start.text_rect)

        pygame.draw.rect(self.screen, reset.color, reset.top_rect)
        self.screen.blit(reset.text_surf, reset.text_rect)

        pygame.draw.rect(self.screen, runge.color, runge.top_rect, border_bottom_left_radius=runge.border_radius
                         , border_top_left_radius=runge.border_radius)
        self.screen.blit(runge.text_surf, runge.text_rect)

        pygame.draw.rect(self.screen, euler.color, euler.top_rect, border_bottom_right_radius=euler.border_radius,
                         border_top_right_radius=euler.border_radius)
        self.screen.blit(euler.text_surf, euler.text_rect)

        # Draws TextBoxes
        for i in range(4):
            for j in range(3):
                ind = i * 3 + j
                const = font.render(constants[ind], 1, (255, 255, 255))
                con_x = i * cell_width // 1.5 + (cell_width - const.get_width()) // 2 + 110
                con_y = j * cell_height + (cell_height - const.get_height()) // 2 + 60
                self.screen.blit(const, (con_x, con_y))
                self.screen.blit(const, (con_x, con_y))

                box = self.box[ind]
                pygame.draw.rect(self.screen, box.fill, box.rect, 0, border_radius=box.border_radius)
                pygame.draw.rect(self.screen, box.color, box.rect, 1, border_radius=box.border_radius)

                text_x = box.x + (box.width - font.size(str(box.value))[0]) // 2
                text_y = box.y + (box.height - font.size(str(box.value))[1]) // 2
                value = font.render(str(box.value), True, 'black')
                self.screen.blit(value, (text_x, text_y))

    def events(self):
        # Event queue
        for event in pygame.event.get():

            pygame.time.set_timer(self.POSVEL, 1000)

            if event.type == pygame.QUIT:
                self.exit = True
            elif event.type == VIDEORESIZE:
                pygame.display.set_mode(event.dict['size'], HWSURFACE | DOUBLEBUF | RESIZABLE)

            mouse_pos = pygame.mouse.get_pos()
            if not self.pause:

                if event.type == self.POSVEL:
                    current_pos = str(tuple(map(int, self.car.get_position())))
                    current_vel = str(tuple(map(int, self.car.get_vel())))
                    self.time = self.time + 1

                    self.tim_len.append(self.time)
                    self.pos_len.append(current_pos)
                    self.vel_len.append(current_vel)
                    print("Position:", list(self.pos_len))
                    print("Velocity:", list(self.vel_len))

                if self.sti.rect.collidepoint(mouse_pos) and pygame.mouse.get_pressed()[0] == 1:
                    self.pause = True
                    self.tim_len.clear()
                    self.pos_len.clear()
                    self.vel_len.clear()
                    del self.car
                    self.reset()

            if self.pause:
                # Checks if buttons are pressed
                if pygame.mouse.get_pressed()[0] == 1:
                    if self.str.top_rect.collidepoint(mouse_pos):
                        self.pause = False
                        self.print_configs(car_config)
                        self.car = car_model.Car(car_pos_x, car_pos_y, car_config, True if self.eul.hold else False)

                    if self.sav.top_rect.collidepoint(mouse_pos):
                        self.save()
                        print(self.con)

                    if self.res.top_rect.collidepoint(mouse_pos):
                        self.reset()

                    if self.kut.top_rect.collidepoint(mouse_pos):
                        self.kut.hold = True
                        self.eul.hold = False
                    elif self.eul.top_rect.collidepoint(mouse_pos):
                        self.eul.hold = True
                        self.kut.hold = False

                self.str.check_press()
                self.sav.check_press()
                self.res.check_press()

                self.kut.check_hold()
                self.eul.check_hold()

                mouse_pos = pygame.mouse.get_pos()
                # Handling mouse events to activate/deactivate TextBox instances
                for i in range(len(self.box)):
                    if self.box[i].rect.collidepoint(mouse_pos):
                        self.box[i].active = True
                    else:
                        self.box[i].active = False
                    if self.box[i].active:
                        self.box[i].color = self.box[i].activecolor
                    else:
                        self.box[i].color = self.box[i].inactivecolor

                # Handling keyboard events for the active TextBox
                if event.type == pygame.KEYDOWN:
                    for i in range(len(self.box)):
                        if self.box[i].active and i != 6:
                            if event.key == pygame.K_BACKSPACE:
                                self.box[i].value = self.box[i].value[:-1]
                                self.con[self.keys[i]] = self.box[i].value
                            elif event.unicode.isdigit() or (event.unicode == '.' and '.' not in self.box[i].value) or (
                                    event.unicode == '-' and not self.box[i].value):
                                # Check if the key is a digit, a dot (.) and there is no dot in the current value,
                                # or if it's a minus sign (-) and the current value is empty
                                self.box[i].value += str(event.unicode)
                                self.con[self.keys[i]] = self.box[i].value

    def run(self):
        while not self.exit:
            # Convert time from milliseconds to seconds
            dt = self.clock.get_time() / 1000
            self.events()

            if not self.pause:

                # User input
                pressed = pygame.key.get_pressed()
                self.controls(self.car, pressed)
                self.update_time = pygame.time.get_ticks()

                # Logic
                car_info = self.car.calculate(dt)
                pos_valid = self.check_boundary(car_info, self.map)
                self.car.update(dt, car_info, pos_valid)
                self.map.update(dt, self.car.get_position())

                # Drawing
                self.screen.fill((10, 21, 151))
                self.drawsimulation(self.car, self.map, self.sti)

                pygame.display.flip()

            elif self.pause:

                self.update_time = 0
                heading = font.render("Configure Simulation Constants", 1, (255, 255, 255))

                self.screen.fill((52, 78, 91))
                self.screen.blit(heading, (240, 30))
                self.drawmenu(self.sav, self.str, self.res, self.kut, self.eul, self.keys)

                pygame.display.flip()

            # Update the clock (Called once per frame)
            self.clock.tick(self.ticks)

        # End of while not self.exit
        pygame.quit()
