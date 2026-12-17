from random import *
import json
import tkinter as tk
from tkinter import messagebox, simpledialog
from pathlib import Path
from shutil import copy2
import pygame
pygame.init()
pygame.mixer.init()

# Game Setup
game_version = 0.5
update_name = "Challenges Abound"

screen = pygame.display.set_mode((560, 480))
pygame.display.set_caption(f"The Dungeon Lurks - v{game_version} - {update_name}")
clock = pygame.time.Clock()
FPS = 60
game_states = ["Menu", "Fight", "Upgrades", "Custom Mode", "Settings", "Class Select", "Mod Maker", "Game Over", "Treasure"]
game_state = game_states[0]
setting_states = ["Main", "Controls", "Guide", "Credits", "Mods"]
setting_state = setting_states[0]
mod_maker_states = ["Home", "Bosses", "Textures"]
mod_maker_state = mod_maker_states[0]
random_bosses = False
binding = False
bind_key = None
active_mod = None
classes = ["Sorcerer", "Wizard", "Ranger", "Cleric"]
score = 0

root = tk.Tk()
root.withdraw()

# Load Save Data
with open("save.json", "r") as f:
    save_data = json.load(f)

money = save_data["copper"] + int(save_data["silver"] * 10) + int(save_data["gold"] * 100) + int(save_data["platinum"] * 1000)
keybinds = save_data["keybinds"]
k_up = keybinds["Up"]
k_down = keybinds["Down"]
k_left = keybinds["Left"]
k_right = keybinds["Right"]
k_shoot = keybinds["Shoot"]
k_super = keybinds["Super"]
k_ult = keybinds["Ultimate"]

def recalc_money():
    md = str(money)
    tmd = ""
    plat = False
    while len(md) < 4:
        md = "0" + md
    if int(list(md)[-1]) > 0: tmd += f"{int(list(md)[-1])} CP "
    if int(list(md)[-2]) > 0: tmd += f"{int(list(md)[-2])} SP "
    if int(list(md)[-3]) > 0: tmd += f"{int(list(md)[-3])} GP "
    for x in list(md)[:-3]:
        if int(x) > 0:
            plat = True
    if plat: 
        for p in list(md)[:-3]: 
            tmd += p
        tmd += " PP"

    if len(tmd) > 0:
        return tmd
    else:
        return "Nothing"

def save_progress():
    save_data["copper"] = money % 10
    save_data["silver"] = (money % 100) // 10
    save_data["gold"] = (money % 1000) // 100
    save_data["platinum"] = money // 1000

    for upgrade in upgrades:
        save_data["upgrades"][upgrade["name"]] = upgrade["level"]

    temp_path = Path("save.json.tmp")

    with temp_path.open("w") as file:
        json.dump(save_data, file, indent=4)

    temp_path.replace("save.json")

def reset_progress():
    save_data["copper"] = 0
    save_data["silver"] = 0
    save_data["gold"] = 0
    save_data["platinum"] = 0

    for upgrade in upgrades:
        save_data["upgrades"][upgrade["name"]] = 0
    
    save_data["class"] = "Sorcerer"
    save_data["class_selected"] = False
    save_data["bonuses_unlocked"] = False

    temp_path = Path("save.json.tmp")

    with temp_path.open("w") as file:
        json.dump(save_data, file, indent=4)

    temp_path.replace("save.json")

money_display = recalc_money()

gamescreen = pygame.Surface((560, 432))
gamescreen_rect = gamescreen.get_rect(topleft=(0, 48))

# Fonts
font = pygame.font.SysFont("Forte", 16)
boss_font = pygame.font.SysFont("Impact", 24)
boss_outline_font = pygame.font.SysFont("Impact", 26, bold=True)
title_font = pygame.font.SysFont("Copperplate Gothic", 48)
subtitle_font = pygame.font.SysFont("Copperplate Gothic", 32)
mid_font = pygame.font.SysFont("Copperplate Gothic", 24)
note_font = pygame.font.SysFont("Copperplate Gothic", 16)

# Colours
D_RED = (191, 0, 0)
RED = (255, 0, 0)
L_RED = (255, 63, 63)
D_ORANGE = (191, 63, 0)
ORANGE = (255, 127, 0)
L_ORANGE = (255, 191, 63)
D_YELLOW = (191, 191, 0)
YELLOW = (255, 255, 0)
L_YELLOW = (255, 255, 63)
D_GREEN = (0, 191, 0)
GREEN = (0, 255, 0)
L_GREEN = (63, 255, 63)
D_CYAN = (0, 191, 191)
CYAN = (0, 255, 255)
L_CYAN = (63, 255, 255)
D_BLUE = (0, 0, 191)
BLUE = (0, 0, 255)
L_BLUE = (63, 63, 255)
D_PURPLE = (127, 0, 191)
PURPLE = (191, 0, 255)
L_PURPLE = (255, 63, 255)
D_PINK = (191, 63, 127)
PINK = (255, 127, 191)
BLACK = (0, 0, 0)
D_GREY = (63, 63, 63)
M_GREY = (127, 127, 127)
L_GREY = (191, 191, 191)
WHITE = (255, 255, 255)

D_UI = (15, 7, 0)
UI = (31, 23, 0)
L_UI = (63, 55, 31)
BG = (15, 11, 0)
BLENDED = (11, 7, 0)

redness = 0

# Sounds
shot_sound = pygame.mixer.Sound("Assets/Audio/shot.mp3")
shot_sound.set_volume(0.3)
blast_sound = pygame.mixer.Sound("Assets/Audio/blast.mp3")
blast_sound.set_volume(0.1)
heal_sound = pygame.mixer.Sound("Assets/Audio/heal.mp3")
hurt_sound = pygame.mixer.Sound("Assets/Audio/hurt.mp3")
hurt_sound.set_volume(0.4)
dodge_sound = pygame.mixer.Sound("Assets/Audio/dodge.mp3")
dodge_sound.set_volume(0.6)

# Functions
def inverse_direction(direction):
    if direction == "N":
        return "S"
    elif direction == "E":
        return "W"
    elif direction == "S":
        return "N"
    elif direction == "W":
        return "E"
    elif direction == "NE":
        return "SW"
    elif direction == "SE":
        return "NW"
    elif direction == "SW":
        return "NE"
    elif direction == "NW":
        return "SE"
    else:
        return "N"

def adjacent_direction(direction):
    if direction == "N":
        return ["NW", "NE"]
    elif direction == "E":
        return ["NE", "SE"]
    elif direction == "S":
        return ["SE", "SW"]
    elif direction == "W":
        return["SW", "NW"]
    elif direction == "NE":
        return ["N", "E"]
    elif direction == "SE":
        return ["E", "S"]
    elif direction == "SW":
        return ["S", "W"]
    elif direction == "NW":
        return ["W", "N"]
    else:
        return ["N", "S"]

def dex(iterable, start=0, step=1):
    return list(range(start, len(iterable), step))

def wrap_text(text, font, max_width):
    words = text.split()
    lines = []
    current_line = ""

    for word in words:
        candidate = f"{current_line} {word}".strip()
        if current_line and font.size(candidate)[0] > max_width:
            lines.append(current_line)
            current_line = word
        else:
            current_line = candidate

    if current_line:
        lines.append(current_line)

    return lines

def rb(t_key): # retrieve bind - rb is just easier :P
    return pygame.key.key_code(keybinds[t_key])

def zigzag(value, amount, start="+", sub=0):
    r_list = []
    for i in range(value):
        if start == "+":
            r_list.append(abs(i % (value // amount) - (value // amount // 2)) - sub)
        else:
            r_list.append(abs((value // amount // 2) - i % (value // amount)) - sub)
    return r_list

def receive_money(amount):
    global money, money_display
    money += amount
    money_display = recalc_money()
    save_progress()

# Player and Enemy Classes
class Player(pygame.sprite.Sprite):
    def __init__(self, pos):
        super().__init__()
        self.image = pygame.Surface((32, 32))
        self.rect = self.image.get_rect(center=pos)
        self.image.fill(BLUE)
        self.size = (32, 32)

        self.player_class = save_data["class"]

        self.shot_speed = 16
        self.shot_damage = 1
        self.shot_shape = (8, 16)
        self.shot_colour = GREEN
        self.shot_particles = (True, D_GREEN)
        self.shot_homing = False
        self.shot_bouncy = 0
        self.shot_seeking = False

        self.super_speed = 2
        self.super_damage = 2
        self.super_shape = (108, 24)
        self.super_colour = YELLOW
        self.super_particles = (False, YELLOW)
        self.super_homing = False
        self.super_bouncy = 0
        self.super_seeking = False
        self.super_mark = 0

        self.ability_name = "Heal"
        self.ability_value = 1
        self.ability_type = "Trigger"
        self.ability_cool = 15000
        self.ability_time = 0

        self.ult_secondary = None
        self.evasion = 0  # Percentile
        self.regen = 0    # Percentile
        self.drain = 0    # Percentile
        
        if self.player_class == "Sorcerer":
            self.speed = 4
            self.max_health = self.health = 20
            self.direction = "N"
            self.shot_cool = 500
            self.shot_time = 0
            self.super_cool = 3000
            self.super_time = 0
            self.ult_used = False
            self.ult_time = 0
            self.ult_duration = 3000
        
        if self.player_class == "Wizard":
            self.speed = 3
            self.max_health = self.health = 15
            self.direction = "N"
            self.shot_cool = 1200
            self.shot_time = 0
            self.super_cool = 5000
            self.super_time = 0
            self.ult_used = False
            self.ult_time = 0
            self.ult_duration = 3000
            self.image.fill(D_PINK)

            self.shot_speed = 24
            self.shot_damage = 2
            self.shot_shape = (8, 8)
            self.shot_colour = L_PURPLE
            self.shot_particles = (True, D_PURPLE)

            self.super_speed = 4
            self.super_damage = 4
            self.super_shape = (48, 48)
            self.super_colour = RED
            self.super_particles = (True, ORANGE)

            self.ability_name = "Lightning"
            self.ability_value = 5
            self.ability_type = "Timed"
            self.ability_cool = 15000
            self.ability_time = 0
        
        if self.player_class == "Ranger":
            self.speed = 3
            self.max_health = self.health = 25
            self.direction = "N"
            self.shot_cool = 800
            self.shot_time = 0
            self.super_cool = 8000
            self.super_time = 0
            self.ult_used = False
            self.ult_time = 0
            self.ult_duration = 3000
            self.image.fill(D_GREEN)

            self.shot_speed = 12
            self.shot_damage = 1
            self.shot_shape = (4, 12)
            self.shot_colour = L_GREY
            self.shot_particles = (False, WHITE)

            self.super_speed = 3
            self.super_damage = 0
            self.super_shape = (12, 12)
            self.super_colour = BG
            self.super_particles = (True, WHITE)
            self.super_mark = 5000

            self.ability_name = "Looter"
            self.ability_value = 5
            self.ability_type = "Passive"
            self.ability_cool = 0
            self.ability_time = 0

        if self.player_class == "Cleric":
            self.speed = 4
            self.max_health = self.health = 25
            self.direction = "N"
            self.shot_cool = 1000
            self.shot_time = 0
            self.super_cool = 5000
            self.super_time = 0
            self.ult_used = False
            self.ult_time = 0
            self.ult_duration = 3000
            self.image.fill(YELLOW)

            self.shot_speed = 6
            self.shot_damage = 1
            self.shot_shape = (8, 8)
            self.shot_colour = L_YELLOW
            self.shot_particles = (False, WHITE)

            self.super_speed = 1
            self.super_damage = 3
            self.super_shape = (24, 24)
            self.super_colour = L_ORANGE
            self.super_particles = (False, L_ORANGE)

            self.ability_name = "Smite"
            self.ability_value = 20
            self.ability_type = "Trigger"
            self.ability_cool = 30000
            self.ability_time = 0

            self.regen = 0.15

        self.final_stand = False
        self.used_final_stand = False

        self.unshrink_time = 0
        self.unshrank = True
        
    def update(self):
        keys = pygame.key.get_pressed()
        if keys[rb("Up")] and self.rect.y > 48:
            self.rect.y -= self.speed
            self.direction = "N"
        if keys[rb("Left")] and self.rect.x > 0:
            self.rect.x -= self.speed
            self.direction = "W"
        if keys[rb("Down")] and self.rect.y < screen.get_height() - 32:
            self.rect.y += self.speed
            self.direction = "S"
        if keys[rb("Right")] and self.rect.x < screen.get_width() - 32:
            self.rect.x += self.speed
            self.direction = "E"
        if keys[rb("Shoot")] and self.shot_cool + self.shot_time < pygame.time.get_ticks():
            shot_sound.play()
            if self.shot_homing:
                fight_group.add(HomingProjectile(self.rect.center, self.shot_shape, self.shot_damage, self.shot_speed, self.direction, self.shot_colour, particles=self.shot_particles, seeking=self.shot_seeking, destructive=True, drain=self.shot_damage if random() < self.drain else 0))
            elif self.shot_bouncy > 0:
                fight_group.add(BouncingProjectile(self.rect.center, self.shot_shape, self.shot_damage, self.shot_speed, self.direction, self.shot_colour, particles=self.shot_particles, seeking=self.shot_seeking, bounces=self.shot_bouncy, destructive=True, drain=self.shot_damage if random() < self.drain else 0))
            else:
                fight_group.add(Projectile(self.rect.center, self.shot_shape, self.shot_damage, self.shot_speed, self.direction, self.shot_colour, particles=self.shot_particles, seeking=self.shot_seeking, destructive=True, drain=self.shot_damage if random() < self.drain else 0))
            self.shot_time = pygame.time.get_ticks()
        if keys[rb("Super")] and self.super_cool + self.super_time < pygame.time.get_ticks():
            blast_sound.play()
            fight_group.add(Projectile(self.rect.center, self.super_shape, self.super_damage, self.super_speed, self.direction, self.super_colour, particles=self.super_particles, seeking=self.super_seeking, destructive=True, mark=self.super_mark))
            self.super_time = pygame.time.get_ticks()
        if keys[rb("Ultimate")] and self.health <= 5 and not self.ult_used:
            heal_sound.play()
            self.health = self.max_health
            self.ult_time = pygame.time.get_ticks()
            self.ult_used = True
        if self.ability_type == "Trigger" and keys[rb("Ability")] and self.ability_cool + self.ability_time < pygame.time.get_ticks():
            if self.ability_name == "Heal":
                for i in range(20):
                    fight_group.add(Particle(self.rect.center, (4, 4), L_GREEN, choice([1, 4]), 4))
                self.health = min(self.max_health, self.health + self.ability_value)
            if self.ability_name == "Smite":
                for i in range(200):
                    fight_group.add(Particle(boss.rect.center, (4, 4), RED, randint(1, 4), 8))
                boss.health -= int(boss.max_health * (self.ability_value / 100))
            self.ability_time = pygame.time.get_ticks()
        
        if self.ult_time + self.ult_duration >= pygame.time.get_ticks() and self.ult_used:
            fight_group.add(Particle(self.rect.center, (4, 4), WHITE, 1, 3), Particle(self.rect.center, (4, 4), WHITE, 2, 3), Particle(self.rect.center, (4, 4), WHITE, 3, 3), Particle(self.rect.center, (4, 4), WHITE, 4, 3))
            if self.used_final_stand:
                fight_group.add(Projectile(self.rect.center, (8, 8), 1, 10, choice(["N", "NE", "NW", "SE", "SW", "S", "E", "W"]), WHITE, destructive=True))
        
        if self.ability_type == "Timed" and self.ability_cool + self.ability_time < pygame.time.get_ticks():
            if self.ability_name == "Lightning":
                for x, y in zip(zigzag(1000, 25, sub=20), range(boss.rect.top - 48)):
                    fight_group.add(Particle((boss.rect.centerx + x, y), (8, 12), L_YELLOW, 2, 0))
                boss.health -= self.ability_value
            self.ability_time = pygame.time.get_ticks()

        if not self.unshrank and self.unshrink_time <= pygame.time.get_ticks():
            self.image = pygame.transform.scale(self.image, self.size)
            self.rect = self.image.get_rect(center=self.rect.center)

        if self.health <= 1 and not self.ult_used and self.final_stand:
            self.health = 5
            self.ult_used = True
            self.ult_time = pygame.time.get_ticks()
            self.used_final_stand = True

        if self.health <= 0:
            self.kill()
    
    def take_damage(self, damage, evasion_mod=0):
        global score
        if uniform(0, 1) > self.evasion + evasion_mod:
            if not (self.ult_time + self.ult_duration >= pygame.time.get_ticks() and self.ult_used):
                hurt_sound.play()
                self.health -= damage
                for i in range(20*damage):
                    fight_group.add(Particle(self.rect.center, (6, 6), RED, randint(1, 4), 3))
                global redness
                redness += damage * 4
                redness = min(redness, 255)
                score -= damage * 10
            else:
                self.health = self.max_health
                score -= 10
        else:
            dodge_sound.play()
            for i in range(10):
                fight_group.add(Particle(self.rect.center, (4, 4), L_PURPLE, randint(1, 4), 3))
            score -= 10
    
    def abort(self):
        pass

    def shrink(self, duration):
        self.image = pygame.transform.scale(self.image, (self.size[0]//2, self.size[1]//2))
        self.rect = self.image.get_rect(center=self.rect.center)
        self.unshrank = False
        self.unshrink_time = pygame.time.get_ticks() + duration
    
    def change_class(self, clss):
        self.player_class = clss

        self.shot_speed = 16
        self.shot_damage = 1
        self.shot_shape = (8, 16)
        self.shot_colour = GREEN
        self.shot_particles = (True, D_GREEN)
        self.shot_homing = False
        self.shot_bouncy = 0
        self.shot_seeking = False

        self.super_speed = 2
        self.super_damage = 2
        self.super_shape = (108, 24)
        self.super_colour = YELLOW
        self.super_particles = (False, YELLOW)
        self.super_homing = False
        self.super_bouncy = 0
        self.super_seeking = False
        self.super_mark = 0

        self.ability_name = "Heal"
        self.ability_value = 1
        self.ability_type = "Trigger"
        self.ability_cool = 15000
        self.ability_time = 0

        self.ult_secondary = None
        self.evasion = 0  # Percentile
        self.regen = 0    # Percentile
        self.drain = 0    # Percentile
        
        if self.player_class == "Sorcerer":
            self.speed = 4
            self.max_health = self.health = 20
            self.direction = "N"
            self.shot_cool = 500
            self.shot_time = 0
            self.super_cool = 3000
            self.super_time = 0
            self.ult_used = False
            self.ult_time = 0
            self.ult_duration = 3000
        
        if self.player_class == "Wizard":
            self.speed = 3
            self.max_health = self.health = 15
            self.direction = "N"
            self.shot_cool = 1200
            self.shot_time = 0
            self.super_cool = 5000
            self.super_time = 0
            self.ult_used = False
            self.ult_time = 0
            self.ult_duration = 3000
            self.image.fill(D_PINK)

            self.shot_speed = 24
            self.shot_damage = 2
            self.shot_shape = (8, 8)
            self.shot_colour = L_PURPLE
            self.shot_particles = (True, D_PURPLE)

            self.super_speed = 4
            self.super_damage = 4
            self.super_shape = (48, 48)
            self.super_colour = RED
            self.super_particles = (True, ORANGE)

            self.ability_name = "Lightning"
            self.ability_value = 5
            self.ability_type = "Timed"
            self.ability_cool = 15000
            self.ability_time = 0
        
        if self.player_class == "Ranger":
            self.speed = 3
            self.max_health = self.health = 25
            self.direction = "N"
            self.shot_cool = 800
            self.shot_time = 0
            self.super_cool = 8000
            self.super_time = 0
            self.ult_used = False
            self.ult_time = 0
            self.ult_duration = 3000
            self.image.fill(D_GREEN)

            self.shot_speed = 12
            self.shot_damage = 1
            self.shot_shape = (4, 12)
            self.shot_colour = L_GREY
            self.shot_particles = (None, WHITE)

            self.super_speed = 3
            self.super_damage = 0
            self.super_shape = (12, 12)
            self.super_colour = BG
            self.super_particles = (True, WHITE)
            self.super_mark = 5000

            self.ability_name = "Looter"
            self.ability_value = 5
            self.ability_type = "Passive"
            self.ability_cool = 0
            self.ability_time = 0

        if self.player_class == "Cleric":
            self.speed = 4
            self.max_health = self.health = 25
            self.direction = "N"
            self.shot_cool = 1000
            self.shot_time = 0
            self.super_cool = 5000
            self.super_time = 0
            self.ult_used = False
            self.ult_time = 0
            self.ult_duration = 3000
            self.image.fill(YELLOW)

            self.shot_speed = 6
            self.shot_damage = 1
            self.shot_shape = (8, 8)
            self.shot_colour = L_YELLOW
            self.shot_particles = (False, WHITE)

            self.super_speed = 1
            self.super_damage = 3
            self.super_shape = (24, 24)
            self.super_colour = L_ORANGE
            self.super_particles = (False, L_ORANGE)

            self.ability_name = "Smite"
            self.ability_value = 20
            self.ability_type = "Trigger"
            self.ability_cool = 30000
            self.ability_time = 0

class Enemy(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.marked_until = 0

    def take_damage(self, damage):
        self.health -= damage
    
    def test_invuln(self):
        hp = self.health
        self.take_damage(1)
        if hp <= self.health:
            self.health = hp
            return True
        else:
            self.health = hp
            return False
    
    def abort(self):
        self.kill()

class Scaffold(Enemy):
    def __init__(self, pos):
        super().__init__()
        self.image = pygame.Surface((64, 64))
        self.image.fill(D_GREY)
        self.rect = self.image.get_rect(center=pos)
        
        self.name = ""
        self.colour = WHITE
        self.alt_colour = M_GREY
        
        self.speed = 2
        self.max_health = self.health = 30
        self.direction = "N"
        self.shot_cool = 800
        self.shot_time = 0
        self.super_cool = 3000
        self.super_time = 0
        
    def update(self):
        if abs(player.rect.x - self.rect.x) > abs(player.rect.y - self.rect.y):
            if player.rect.x > self.rect.x:
                if self.rect.x < screen.get_width() - self.rect.w:
                    self.rect.x += self.speed
                    self.direction = "E"
            else:
                if self.rect.x > 0:
                    self.rect.x -= self.speed
                    self.direction = "W"
        else:
            if player.rect.y > self.rect.y:
                if self.rect.y < screen.get_height() - self.rect.h:
                    self.rect.y += self.speed
                    self.direction = "S"
            else:
                if self.rect.y > 48:
                    self.rect.y -= self.speed
                    self.direction = "N"
        
        if self.shot_cool + self.shot_time < pygame.time.get_ticks():
            fight_group.add(Projectile(self.rect.center, (8, 16), 1, 8, self.direction, WHITE, target_type=Player, particles=[True, WHITE]))
            self.shot_time = pygame.time.get_ticks()
        
        if self.super_cool + self.super_time < pygame.time.get_ticks():
            fight_group.add(Projectile(self.rect.center, (48, 8), 1, 2, self.direction, WHITE, target_type=Player, particles=[True, WHITE]))
            self.super_time = pygame.time.get_ticks()
        
        if self.health <= 0:
            receive_money(randint(1, 10))
            self.kill()
        elif self.health > self.max_health:
            self.health = self.max_health

class Dummy(Enemy):
    def __init__(self, pos):
        super().__init__()
        self.image = pygame.Surface((64, 64))
        self.image.fill(M_GREY)
        self.rect = self.image.get_rect(center=pos)
        
        self.name = "Training Dummy"
        self.colour = WHITE
        self.alt_colour = BLACK
        
        self.speed = 0
        self.max_health = self.health = 100
        self.direction = "N"
        self.shot_cool = 10000
        self.shot_time = 0
        self.super_cool = 30000
        self.super_time = 0
        
    def update(self):
        if abs(player.rect.x - self.rect.x) > abs(player.rect.y - self.rect.y):
            if player.rect.x > self.rect.x:
                if self.rect.x < screen.get_width() - self.rect.w:
                    self.rect.x += self.speed
                    self.direction = "E"
            else:
                if self.rect.x > 0:
                    self.rect.x -= self.speed
                    self.direction = "W"
        else:
            if player.rect.y > self.rect.y:
                if self.rect.y < screen.get_height() - self.rect.h:
                    self.rect.y += self.speed
                    self.direction = "S"
            else:
                if self.rect.y > 48:
                    self.rect.y -= self.speed
                    self.direction = "N"
        
        if self.health <= 75:
            if self.shot_cool + self.shot_time < pygame.time.get_ticks():
                fight_group.add(Projectile(self.rect.center, (8, 16), 1, 8, self.direction, WHITE, target_type=Player, particles=[True, WHITE]))
                self.shot_time = pygame.time.get_ticks()
        
            if self.super_cool + self.super_time < pygame.time.get_ticks():
                fight_group.add(Projectile(self.rect.center, (48, 8), 1, 2, self.direction, WHITE, target_type=Player, particles=[False, WHITE]))
                self.super_time = pygame.time.get_ticks()
        
        if self.health <= 0:
            receive_money(randint(1, 10))
            self.kill()
        elif self.health > self.max_health:
            self.health = self.max_health

class Mage(Enemy):
    def __init__(self, pos):
        super().__init__()
        self.image = pygame.Surface((64, 64))
        self.image.fill(PURPLE)
        self.rect = self.image.get_rect(center=pos)
        
        self.name = "The Mage"
        self.colour = PURPLE
        self.alt_colour = D_PURPLE
        
        self.speed = 2
        self.max_health = self.health = 20
        self.direction = "N"
        self.shot_cool = 1500
        self.shot_time = 0
        self.super_cool = 3500
        self.super_time = 0
        
    def update(self):
        if abs(player.rect.x - self.rect.x) > abs(player.rect.y - self.rect.y):
            if player.rect.x > self.rect.x:
                if self.rect.x < screen.get_width() - 64:
                    self.rect.x += self.speed
                    self.direction = "E"
            else:
                if self.rect.x > 0:
                    self.rect.x -= self.speed
                    self.direction = "W"
        else:
            if player.rect.y > self.rect.y:
                if self.rect.y < screen.get_height() - 64:
                    self.rect.y += self.speed
                    self.direction = "S"
            else:
                if self.rect.y > 48: 
                    self.rect.y -= self.speed
                    self.direction = "N"
        
        if self.shot_cool + self.shot_time < pygame.time.get_ticks():
            if self.health > 5:
                fight_group.add(Projectile(self.rect.center, (32, 32), 3, 4, self.direction, RED, target_type=Player, particles=[True, ORANGE], destructive=True))
                if self.health < 10:
                    fight_group.add(Projectile(self.rect.center, (32, 32), 3, 4, inverse_direction(self.direction), RED, target_type=Player, particles=[True, ORANGE], destructive=True))
            else:
                self.shot_cool = self.health * 300
                fight_group.add(Projectile(self.rect.center, (24, 24), 2, 8, "N", RED, target_type=Player, particles=[True, ORANGE], destructive=True))
                fight_group.add(Projectile(self.rect.center, (24, 24), 2, 8, "E", RED, target_type=Player, particles=[True, ORANGE], destructive=True))
                fight_group.add(Projectile(self.rect.center, (24, 24), 2, 8, "S", RED, target_type=Player, particles=[True, ORANGE], destructive=True))
                fight_group.add(Projectile(self.rect.center, (24, 24), 2, 8, "W", RED, target_type=Player, particles=[True, ORANGE], destructive=True))
                
            self.shot_time = pygame.time.get_ticks()
        
        if self.super_cool + self.super_time < pygame.time.get_ticks():
            fight_group.add(Projectile(self.rect.center, (16, 16), 2, 3, self.direction, PINK, target_type=Player, particles=[True, D_PINK], seeking=True))
            self.super_time = pygame.time.get_ticks()
        
        if self.health <= 0:
            receive_money(randint(3, 10))
            self.kill()
        
        if self.health > self.max_health:
            self.health = self.max_health

class Bomber(Enemy):
    def __init__(self, pos):
        super().__init__()
        self.image = pygame.Surface((64, 64))
        self.image.fill(D_GREY)
        self.rect = self.image.get_rect(center=pos)
        
        self.name = "The Bomber"
        self.colour = D_RED
        self.alt_colour = D_PINK
        
        self.speed = 2
        self.max_health = self.health = 30
        self.direction = "N"
        self.shot_cool = 2000
        self.shot_time = 0
        self.super_cool = 10000
        self.super_time = 0
        
    def update(self):
        if abs(player.rect.x - self.rect.x) > abs(player.rect.y - self.rect.y):
            if player.rect.x > self.rect.x:
                if self.rect.x < screen.get_width() - 64:
                    self.rect.x += self.speed
                    self.direction = "E"
            else:
                if self.rect.x > 0:
                    self.rect.x -= self.speed
                    self.direction = "W"
        else:
            if player.rect.y > self.rect.y:
                if self.rect.y < screen.get_height() - 64:
                    self.rect.y += self.speed
                    self.direction = "S"
            else:
                if self.rect.y > 48:
                    self.rect.y -= self.speed
                    self.direction = "N"
        
        if self.shot_cool + self.shot_time < pygame.time.get_ticks():
            fight_group.add(Projectile(self.rect.center, (20, 20), 1, 8, choice(["N", "E", "S", "W"]), M_GREY, target_type=Player, particles=[True, ORANGE], seeking=True))
            self.shot_cool = self.health * 50 + 500
            self.shot_time = pygame.time.get_ticks()
        
        if self.super_cool + self.super_time < pygame.time.get_ticks():
            for i in range(50):
                fight_group.add(Particle(self.rect.center, (4, 4), L_GREEN, choice([1, 4]), 3))
            self.health += (player.max_health - player.health)//2
            
            self.super_time = pygame.time.get_ticks()
        
        if self.health <= 0:
            receive_money(randint(3, 10))
            self.kill()
        
        if self.health > self.max_health:
            self.health = self.max_health

class Cleric(Enemy):
    def __init__(self, pos):
        super().__init__()
        self.image = pygame.Surface((48, 48))
        self.image.fill(YELLOW)
        self.rect = self.image.get_rect(center=pos)
        
        self.name = "The Cleric"
        self.colour = YELLOW
        self.alt_colour = WHITE
        
        self.speed = 1
        self.max_health = self.health = 20
        self.direction = "N"
        self.shot_cool = 800
        self.shot_time = 0
        self.super_cool = 3000
        self.super_time = 0
        self.spec_cool = 10000
        self.spec_time = 0
        self.spec_duration = 1000
        self.pointing = "N"
        self.seek = False
        
    def update(self):
        if abs(player.rect.x - self.rect.x) > abs(player.rect.y - self.rect.y):
            if player.rect.x > self.rect.x:
                if self.rect.x < screen.get_width() - 48:
                    self.rect.x += self.speed
                    self.direction = "E"
            else:
                if self.rect.x > 0:
                    self.rect.x -= self.speed
                    self.direction = "W"
        else:
            if player.rect.y > self.rect.y:
                if self.rect.y < screen.get_height() - 48:
                    self.rect.y += self.speed
                    self.direction = "S"
            else:
                if self.rect.y > 48:
                    self.rect.y -= self.speed
                    self.direction = "N"
        
        if self.shot_cool + self.shot_time < pygame.time.get_ticks():
            fight_group.add(Projectile(self.rect.center, (16, 32), 1, 7, self.pointing, L_YELLOW, target_type=Player, seeking=self.seek, destructive=True))
            self.shot_time = pygame.time.get_ticks()
        
        if self.super_cool + self.super_time < pygame.time.get_ticks():
            for i in range(50):
                j = choice([1, 4])
                fight_group.add(Particle(self.rect.center, (8, 4), L_GREEN, j, 3))
                fight_group.add(Particle(self.rect.center, (4, 8), L_GREEN, j, 3))
            self.health += 1
            
            self.super_time = pygame.time.get_ticks()
        
        if self.spec_cool + self.spec_time < pygame.time.get_ticks():
            self.spec_time = pygame.time.get_ticks()
        
        if self.spec_time + self.spec_duration > pygame.time.get_ticks():
            self.shot_cool = 80
            self.pointing = choice(["N", "E", "S", "W"])
            self.seek = True
        else:
            self.shot_cool = 800
            self.pointing = self.direction
            self.seek = False 
        
        if self.health <= 0:
            receive_money(randint(3, 10))
            self.kill()
        
        if self.health > self.max_health:
            self.health = self.max_health

class Warper(Enemy):
    def __init__(self, pos):
        super().__init__()
        self.image = pygame.Surface((24, 24))
        self.image.fill(D_PINK)
        self.rect = self.image.get_rect(center=pos)
        
        self.name = "The Warper"
        self.colour = PINK
        self.alt_colour = D_PINK
        
        self.speed = 3
        self.max_health = self.health = 30
        self.direction = "N"
        self.shot_cool = 1500
        self.shot_time = 0
        self.super_cool = 3000
        self.super_time = 0
        self.extra_triggered = True
        self.screen_presets = [(560, 480), (480, 560), (720, 320), (320, 320), (960, 120), (320, 540), (800, 360), (650, 650), (840, 650), (1000, 80)]
        
    def update(self):
        global screen, player
        if abs(player.rect.x - self.rect.x) > abs(player.rect.y - self.rect.y):
            if player.rect.x > self.rect.x:
                if self.rect.x < screen.get_width() - 24:
                    self.rect.x += self.speed
                    self.direction = "E"
            else:
                if self.rect.x > 0:
                    self.rect.x -= self.speed
                    self.direction = "W"
        else:
            if player.rect.y > self.rect.y:
                if self.rect.y < screen.get_height() - 24:
                    self.rect.y += self.speed
                    self.direction = "S"
            else:
                if self.rect.y > 48:
                    self.rect.y -= self.speed
                    self.direction = "N"
        
        global gamescreen, gamescreen_rect

        if self.shot_cool + self.shot_time < pygame.time.get_ticks():
            fight_group.add(Projectile(self.rect.center, (16, 16), 2, 8, self.direction, L_PURPLE, target_type=Player, particles=[True, D_PURPLE]))
            fight_group.add(Projectile(self.rect.center, (16, 16), 2, 8, self.direction, L_PURPLE, target_type=Player, particles=[True, D_PURPLE], delay=20))
            self.shot_time = pygame.time.get_ticks()
        
        if self.super_cool + self.super_time + 900 < pygame.time.get_ticks():
            screen_size = choice(self.screen_presets)
            screen = pygame.display.set_mode(screen_size)
            gamescreen = pygame.Surface((screen_size[0], screen_size[1] - 48))
            gamescreen_rect = gamescreen.get_rect(topleft=(0, 48))
            self.rect.center = (24, 72)
            player.rect.center = (screen.get_width(), screen.get_height())
            player.shrink(3000)
            self.extra_triggered = False
            
            self.super_cool = 3000 + (self.health/self.max_health) * 2000
            self.super_time = pygame.time.get_ticks()
        
        if self.super_cool + self.super_time - 50 < pygame.time.get_ticks() and random() * 30 > self.health and not self.extra_triggered:
            screen_size = choice(self.screen_presets)
            screen = pygame.display.set_mode(screen_size)
            gamescreen = pygame.Surface((screen_size[0], screen_size[1] - 48))
            gamescreen_rect = gamescreen.get_rect(topleft=(0, 48))
            self.rect.center = (24, 72)
            player.rect.center = (screen.get_width(), screen.get_height())
            self.extra_triggered = True
        
        if self.health <= 0:
            receive_money(randint(3, 10))
            screen = pygame.display.set_mode((560, 480))
            gamescreen = pygame.Surface((560, 432))
            gamescreen_rect = gamescreen.get_rect(topleft=(0, 48))
            self.kill()
        
        if self.health > self.max_health:
            self.health = self.max_health
    
    def abort(self):
        global screen, gamescreen, gamescreen_rect
        screen = pygame.display.set_mode((560, 480))
        gamescreen = pygame.Surface((560, 432))
        gamescreen_rect = gamescreen.get_rect(topleft=(0, 48))
        self.kill()

class Defender(Enemy):
    def __init__(self, pos):
        super().__init__()
        self.image = pygame.Surface((64, 64))
        self.image.fill(L_ORANGE)
        self.rect = self.image.get_rect(center=pos)
        
        self.name = "The Solemn Defender"
        self.colour = L_ORANGE
        self.alt_colour = YELLOW
        
        self.speed = 0
        self.max_health = self.health = 80
        self.direction = "N"
        self.shot_cool = 50
        self.shot_time = 0
        self.burst_duration = 10000
        self.burst_cool = 5000
        self.burst_dir = 0 # 0 is Straight, 1 is Diagonal
        self.burst_time = pygame.time.get_ticks()
        self.super_cool = 500
        self.super_time = 0
        
    def update(self):
        now = pygame.time.get_ticks()
        burst_elapsed = now - self.burst_time
        burst_active = burst_elapsed < self.burst_duration

        if abs(player.rect.x - self.rect.x) > abs(player.rect.y - self.rect.y):
            if player.rect.x > self.rect.x:
                if self.rect.x < screen.get_width() - 64:
                    self.rect.x += self.speed
                    self.direction = "E"
            else:
                if self.rect.x > 0:
                    self.rect.x -= self.speed
                    self.direction = "W"
        else:
            if player.rect.y > self.rect.y:
                if self.rect.y < screen.get_height() - 64:
                    self.rect.y += self.speed
                    self.direction = "S"
            else:
                if self.rect.y > 48:
                    self.rect.y -= self.speed
                    self.direction = "N"
        
        if burst_active and self.shot_cool + self.shot_time < now:
            if self.burst_dir == 0:
                fight_group.add(Projectile(self.rect.center, (24, 64), 1, 16, "N", WHITE, target_type=Player, particles=[False, None], destructive=True))
                fight_group.add(Projectile(self.rect.center, (24, 64), 1, 16, "E", WHITE, target_type=Player, particles=[False, None], destructive=True))
                fight_group.add(Projectile(self.rect.center, (24, 64), 1, 16, "S", WHITE, target_type=Player, particles=[False, None], destructive=True))
                fight_group.add(Projectile(self.rect.center, (24, 64), 1, 16, "W", WHITE, target_type=Player, particles=[False, None], destructive=True))
            else:
                fight_group.add(Projectile(self.rect.center, (24, 24), 1, 16, "NE", WHITE, target_type=Player, particles=[False, None], destructive=True))
                fight_group.add(Projectile(self.rect.center, (24, 24), 1, 16, "NW", WHITE, target_type=Player, particles=[False, None], destructive=True))
                fight_group.add(Projectile(self.rect.center, (24, 24), 1, 16, "SE", WHITE, target_type=Player, particles=[False, None], destructive=True))
                fight_group.add(Projectile(self.rect.center, (24, 24), 1, 16, "SW", WHITE, target_type=Player, particles=[False, None], destructive=True))

            self.shot_time = now
        
        warning_elapsed = burst_elapsed - (self.burst_duration + self.burst_cool - 2500)
        if (0 <= warning_elapsed < 2250
                and warning_elapsed // 500 != (warning_elapsed - clock.get_time()) // 500):
            fight_group.add(ParticleEmitter((140, 120), (2, 2), GREEN, 8, 200))
            fight_group.add(ParticleEmitter((420, 120), (2, 2), GREEN, 8, 200))
            fight_group.add(ParticleEmitter((140, 360), (2, 2), GREEN, 8, 200))
            fight_group.add(ParticleEmitter((420, 360), (2, 2), GREEN, 8, 200))

        if burst_elapsed >= self.burst_duration + self.burst_cool:
            self.burst_time = now
            if self.health > 25 or randint(0, 1):
                self.burst_dir = 0
            else:
                self.burst_dir = 1

        if self.super_cool + self.super_time < pygame.time.get_ticks():
            for i in range(4 - int(self.health/20)):
                if randint(1, 2) == 1:
                    fight_group.add(Projectile((17, randint(57, 471)), (24, 64), 1, 24, "E", RED, target_type=Player, particles=[False, None], delay=30, destructive=True))
                else:
                    fight_group.add(Projectile((543, randint(57, 471)), (24, 64), 1, 24, "W", RED, target_type=Player, particles=[False, None], delay=30, destructive=True))
            
                if randint(1, 2) == 1:
                    fight_group.add(Projectile((randint(9, 551), 65), (24, 64), 1, 24, "S", RED, target_type=Player, particles=[False, None], delay=30, destructive=True))
                else:
                    fight_group.add(Projectile((randint(9, 551), 463), (24, 64), 1, 24, "N", RED, target_type=Player, particles=[False, None], delay=30, destructive=True))
            
            self.super_time = pygame.time.get_ticks()
            self.super_cool = self.health * 40 + 800

        if self.health <= 0:
            receive_money(randint(10, 20))
            self.kill()
        
        if self.health > self.max_health:
            self.health = self.max_health

    def take_damage(self, damage):
        now = pygame.time.get_ticks()
        burst_active = now - self.burst_time < self.burst_duration
        if burst_active:
            self.health = min(self.max_health, self.health + 1)
        else:
            self.health -= damage

class Twister(Enemy):
    def __init__(self, pos):
        super().__init__()
        self.image = pygame.Surface((64, 64))
        self.image.fill(L_RED)
        self.rect = self.image.get_rect(center=pos)
        
        self.name = "The Twister"
        self.colour = RED
        self.alt_colour = D_RED
        
        self.speed = 1
        self.max_health = self.health = 40
        self.direction = "N"
        self.shot_cool = 100
        self.shot_time = 0
        self.super_cool = 15000
        self.super_time = 0

        self.dir_index = 0
        self.directions = ["N", "NE", "E", "SE", "S", "SW", "W", "NW"]
        
    def update(self):
        if abs(player.rect.x - self.rect.x) > abs(player.rect.y - self.rect.y):
            if player.rect.x > self.rect.x:
                if self.rect.x < screen.get_width() - 64:
                    self.rect.x += self.speed
                    self.direction = "E"
            else:
                if self.rect.x > 0:
                    self.rect.x -= self.speed
                    self.direction = "W"
        else:
            if player.rect.y > self.rect.y:
                if self.rect.y < screen.get_height() - 64:
                    self.rect.y += self.speed
                    self.direction = "S"
            else:
                if self.rect.y > 48:
                    self.rect.y -= self.speed
                    self.direction = "N"
        
        if self.shot_cool + self.shot_time < pygame.time.get_ticks():
            fight_group.add(Projectile(self.rect.center, (8, 8), 1, 12, self.directions[int(self.dir_index)], WHITE, target_type=Player, particles=[False, None]))
            if self.health <= 20:
                fight_group.add(Projectile(self.rect.center, (8, 8), 1, 12, inverse_direction(self.directions[int(self.dir_index)]), WHITE, target_type=Player, particles=[False, None]))
            self.dir_index += 0.2
            if self.dir_index >= 8:
                self.dir_index = 0
            self.shot_time = pygame.time.get_ticks()
        
        if self.super_cool + self.super_time < pygame.time.get_ticks():
            for i in range(9):
                fight_group.add(Projectile((-i * 32 + 543, 463), (16, 16), 1, 8, "NW", ORANGE, target_type=Player, particles=[False, None], delay=i * 45 + 30, destructive=True))
                fight_group.add(Projectile((i * 32 + 17, 463), (16, 16), 1, 8, "NE", ORANGE, target_type=Player, particles=[False, None], delay=(9 - i) * 45 + 150, destructive=True))
                fight_group.add(Projectile((-i * 32 + 543, 463), (16, 16), 1, 8, "NW", ORANGE, target_type=Player, particles=[False, None], delay=(9 - i) * 45 + 30, destructive=True))
                fight_group.add(Projectile((i * 32 + 17, 463), (16, 16), 1, 8, "NE", ORANGE, target_type=Player, particles=[False, None], delay=i * 45 + 150, destructive=True))
            
            self.super_time = pygame.time.get_ticks()
        
        if self.health <= 0:
            receive_money(randint(5, 12))
            self.kill()
        
        if self.health > self.max_health:
            self.health = self.max_health

class Vampire(Enemy):
    def __init__(self, pos):
        super().__init__()
        self.image = pygame.Surface((40, 40))
        self.image.fill(D_RED)
        self.rect = self.image.get_rect(center=pos)
        
        self.name = "Count Necros"
        self.colour = D_RED
        self.alt_colour = D_GREY
        
        self.speed = 3
        self.max_health = self.health = 10
        self.direction = "N"
        self.shot_cool = 1500
        self.shot_time = 0
        self.super_cool = 3000
        self.super_time = 0
        
    def update(self):
        if abs(player.rect.x - self.rect.x) > abs(player.rect.y - self.rect.y):
            if player.rect.x > self.rect.x:
                if self.rect.x < screen.get_width() - 40:
                    self.rect.x += self.speed
                    self.direction = "E"
            else:
                if self.rect.x > 0:
                    self.rect.x -= self.speed
                    self.direction = "W"
        else:
            if player.rect.y > self.rect.y:
                if self.rect.y < screen.get_height() - 40:
                    self.rect.y += self.speed
                    self.direction = "S"
            else:
                if self.rect.y > 48:
                    self.rect.y -= self.speed
                    self.direction = "N"
        
        if self.shot_cool + self.shot_time < pygame.time.get_ticks():
            fight_group.add(Projectile(self.rect.center, (10, 10), 2, 2, "N", RED, target_type=Player, particles=[True, L_RED], drain=1))
            fight_group.add(Projectile(self.rect.center, (10, 10), 1, 2, "NE", D_RED, target_type=Player, particles=[True, L_RED], drain=2))
            fight_group.add(Projectile(self.rect.center, (10, 10), 2, 2, "E", RED, target_type=Player, particles=[True, L_RED], drain=1))
            fight_group.add(Projectile(self.rect.center, (10, 10), 1, 2, "SE", D_RED, target_type=Player, particles=[True, L_RED], drain=2))
            fight_group.add(Projectile(self.rect.center, (10, 10), 2, 2, "S", RED, target_type=Player, particles=[True, L_RED], drain=1))
            fight_group.add(Projectile(self.rect.center, (10, 10), 1, 2, "SW", D_RED, target_type=Player, particles=[True, L_RED], drain=2))
            fight_group.add(Projectile(self.rect.center, (10, 10), 2, 2, "W", RED, target_type=Player, particles=[True, L_RED], drain=1))
            fight_group.add(Projectile(self.rect.center, (10, 10), 1, 2, "NW", D_RED, target_type=Player, particles=[True, L_RED], drain=2))
            self.shot_time = pygame.time.get_ticks()
        
        if self.super_cool + self.super_time < pygame.time.get_ticks():
            for i in range(randint(1, 3)):
                if randint(1, 2) == 1:
                    fight_group.add(Projectile((17, randint(57, 471)), (24, 64), 1, 24, "E", RED, target_type=Player, particles=[False, None], delay=10, destructive=True))
                else:
                    fight_group.add(Projectile((543, randint(57, 471)), (24, 64), 1, 24, "W", RED, target_type=Player, particles=[False, None], delay=10, destructive=True))
            
                if randint(1, 2) == 1:
                    fight_group.add(Projectile((randint(9, 551), 65), (24, 64), 1, 24, "S", RED, target_type=Player, particles=[False, None], delay=10, destructive=True))
                else:
                    fight_group.add(Projectile((randint(9, 551), 463), (24, 64), 1, 24, "N", RED, target_type=Player, particles=[False, None], delay=10, destructive=True))
            
            self.super_time = pygame.time.get_ticks()
        
        if self.health <= 0:
            receive_money(randint(15, 25))
            self.kill()
        
        if self.health > self.max_health:
            self.health = self.max_health

class Summoned(Enemy):
    def __init__(self, pos):
        super().__init__()
        self.image = pygame.Surface((24, 24))
        self.image.fill(D_BLUE)
        self.rect = self.image.get_rect(center=pos)
        
        self.name = "Summoned"
        self.colour = D_BLUE
        self.alt_colour = D_PURPLE
        
        self.speed = 2
        self.max_health = self.health = 5
        self.direction = "N"
        self.shot_cool = 1500
        self.shot_time = 0
        
    def update(self):
        if abs(player.rect.x - self.rect.x) > abs(player.rect.y - self.rect.y):
            if player.rect.x > self.rect.x:
                if self.rect.x < screen.get_width() - 24:
                    self.rect.x += self.speed
                    self.direction = "E"
            else:
                if self.rect.x > 0:
                    self.rect.x -= self.speed
                    self.direction = "W"
        else:
            if player.rect.y > self.rect.y:
                if self.rect.y < screen.get_height() - 24:
                    self.rect.y += self.speed
                    self.direction = "S"
            else:
                if self.rect.y > 48: 
                    self.rect.y -= self.speed
                    self.direction = "N"
        
        if self.shot_cool + self.shot_time < pygame.time.get_ticks():
            fight_group.add(Projectile(self.rect.center, (5, 10), 1, 8, self.direction, D_GREEN, target_type=Player, particles=[True, GREEN]))
                
            self.shot_time = pygame.time.get_ticks()
        
        if self.health <= 0:
            self.kill()

class Summoner(Enemy):
    def __init__(self, pos):
        super().__init__()
        self.image = pygame.Surface((64, 64))
        self.image.fill(D_GREEN)
        self.rect = self.image.get_rect(center=pos)
        
        self.name = "The Summoner"
        self.colour = D_GREEN
        self.alt_colour = GREEN
        
        self.speed = 1
        self.max_health = self.health = 25
        self.direction = "N"
        self.shot_cool = 2000
        self.shot_time = 0
        self.super_cool = 20000
        self.super_time = 0
        
    def update(self):
        if abs(player.rect.x - self.rect.x) > abs(player.rect.y - self.rect.y):
            if player.rect.x > self.rect.x:
                if self.rect.x < screen.get_width() - 64:
                    self.rect.x += self.speed
                    self.direction = "E"
            else:
                if self.rect.x > 0:
                    self.rect.x -= self.speed
                    self.direction = "W"
        else:
            if player.rect.y > self.rect.y:
                if self.rect.y < screen.get_height() - 64:
                    self.rect.y += self.speed
                    self.direction = "S"
            else:
                if self.rect.y > 48:
                    self.rect.y -= self.speed
                    self.direction = "N"
        
        if self.shot_cool + self.shot_time < pygame.time.get_ticks():
            fight_group.add(Projectile(self.rect.center, (10, 20), 1, 16, self.direction, D_ORANGE, target_type=Player, particles=[True, L_GREEN]))
            fight_group.add(Projectile(self.rect.center, (10, 20), 1, 16, self.direction, D_ORANGE, target_type=Player, particles=[True, L_GREEN], delay=30))
            fight_group.add(Projectile(self.rect.center, (10, 20), 1, 16, self.direction, D_ORANGE, target_type=Player, particles=[True, L_GREEN], delay=45))
            self.shot_time = pygame.time.get_ticks()
        
        if self.super_cool + self.super_time < pygame.time.get_ticks():
            fight_group.add(Summoned(self.rect.center))
            
            self.super_time = pygame.time.get_ticks()
        
        if self.health <= 0:
            receive_money(randint(5, 12))
            self.kill()
        
        if self.health > self.max_health:
            self.health = self.max_health

class Artificer(Enemy):
    def __init__(self, pos):
        super().__init__()
        self.image = pygame.Surface((48, 48))
        self.image.fill(YELLOW)
        self.rect = self.image.get_rect(center=pos)
        
        self.name = "The Artificer"
        self.colour = YELLOW
        self.alt_colour = L_ORANGE
        
        self.speed = 1
        self.max_health = self.health = 25
        self.direction = "N"
        self.shot_cool = 1750
        self.shot_time = 0
        self.super_cool = 5000
        self.super_time = 0
        self.ability_cool = 3500
        self.ability_time = 0
        
        self.charges = 0
        self.bullets = 1

    def update(self):
        if abs(player.rect.x - self.rect.x) > abs(player.rect.y - self.rect.y):
            if player.rect.x > self.rect.x:
                if self.rect.x < screen.get_width() - 48:
                    self.rect.x += self.speed
                    self.direction = "E"
            else:
                if self.rect.x > 0:
                    self.rect.x -= self.speed
                    self.direction = "W"
        else:
            if player.rect.y > self.rect.y:
                if self.rect.y < screen.get_height() - 48:
                    self.rect.y += self.speed
                    self.direction = "S"
            else:
                if self.rect.y > 48:
                    self.rect.y -= self.speed
                    self.direction = "N"
        
        if self.shot_cool + self.shot_time < pygame.time.get_ticks():
            for i in range(self.bullets):
                fight_group.add(HomingProjectile(self.rect.center, (20, 20), 1, 2, self.direction, D_GREY, target_type=Player, particles=[False, None], delay=30*i))
            self.shot_time = pygame.time.get_ticks()
        
        if self.super_cool + self.super_time < pygame.time.get_ticks():
            for i in range(50):
                fight_group.add(Particle(self.rect.center, (8, 8), ORANGE, choice([1, 4]), 3))
            self.charges += 1
            if self.super_cool > 1500:
                self.super_cool -= 100
            self.super_time = pygame.time.get_ticks()
        
        if self.ability_cool + self.ability_time < pygame.time.get_ticks():
            for i in range(50):
                fight_group.add(Particle(self.rect.center, (4, 4), WHITE, choice([1, 4]), 3))
            for i in range(self.charges):
                if not randint(0, 9):
                    self.bullets += 1
            self.ability_time = pygame.time.get_ticks()

        if self.health <= 0:
            receive_money(randint(5, 12))
            self.kill()
        
        if self.health > self.max_health:
            self.health = self.max_health

class Sorcerer(Enemy):
    def __init__(self, pos):
        super().__init__()
        self.image = pygame.Surface((64, 64))
        self.image.fill(L_PURPLE)
        self.rect = self.image.get_rect(center=pos)
        
        self.name = "The Sorcerer"
        self.colour = PURPLE
        self.alt_colour = PINK
        
        self.speed = 2
        self.max_health = self.health = 30
        self.direction = "N"
        self.shot_cool = 2000
        self.shot_time = 0
        self.super_cool = 5000
        self.super_time = 0
        self.metamagic_text = font.render("Fast", True, WHITE)

        self.metamagic_options = ["Large", "Fast", "Powerful", "Drain", "Split", "Homing", "Shadow", "Double"]
        self.active_metamagic = ["Fast"]
        
    def update(self):
        size = [16, 16]
        speed = 12
        damage = 1
        drain = 0
        split = False
        homing = False
        opacity = 255
        doubles = 1
        proj_colour = L_BLUE
        destructive = False

        if abs(player.rect.x - self.rect.x) > abs(player.rect.y - self.rect.y):
            if player.rect.x > self.rect.x:
                if self.rect.x < screen.get_width() - 64:
                    self.rect.x += self.speed
                    self.direction = "E"
            else:
                if self.rect.x > 0:
                    self.rect.x -= self.speed
                    self.direction = "W"
        else:
            if player.rect.y > self.rect.y:
                if self.rect.y < screen.get_height() - 64:
                    self.rect.y += self.speed
                    self.direction = "S"
            else:
                if self.rect.y > 48:
                    self.rect.y -= self.speed
                    self.direction = "N"
        
        if self.shot_cool + self.shot_time < pygame.time.get_ticks():
            for meta in self.active_metamagic:
                if meta == "Large":
                    size[0] += 10
                    size[1] += 10
                    destructive = True
                if meta == "Fast": speed += 4
                if meta == "Powerful": damage += 1
                if meta == "Drain": drain += 1
                if meta == "Split": split = True
                if meta == "Homing": homing = True
                if meta == "Shadow":
                    opacity -= 50
                    if opacity < 5: opacity = 5
                    proj_colour = BLACK
                if meta == "Double":
                    doubles += 1

            for i in range(doubles):
                if homing:
                    fight_group.add(HomingProjectile(self.rect.center, size, damage, speed//4, self.direction, proj_colour, target_type=Player, particles=[True, D_BLUE], delay=i*20, drain=drain, alpha=opacity))
                    if split:
                        fight_group.add(HomingProjectile(self.rect.center, size, damage, speed//4, adjacent_direction(self.direction)[0], proj_colour, target_type=Player, particles=[True, D_BLUE], delay=i*20, drain=drain, alpha=opacity))
                        fight_group.add(HomingProjectile(self.rect.center, size, damage, speed//4, adjacent_direction(self.direction)[1], proj_colour, target_type=Player, particles=[True, D_BLUE], delay=i*20, drain=drain, alpha=opacity))
                else:
                    fight_group.add(Projectile(self.rect.center, size, damage, speed, self.direction, proj_colour, target_type=Player, particles=[True, D_BLUE], delay=i*20, drain=drain, alpha=opacity, destructive=destructive))
                    if split:
                        fight_group.add(Projectile(self.rect.center, size, damage, speed, adjacent_direction(self.direction)[0], proj_colour, target_type=Player, particles=[True, D_BLUE], delay=i*20, drain=drain, alpha=opacity, destructive=destructive))
                        fight_group.add(Projectile(self.rect.center, size, damage, speed, adjacent_direction(self.direction)[1], proj_colour, target_type=Player, particles=[True, D_BLUE], delay=i*20, drain=drain, alpha=opacity, destructive=destructive))
                
            self.shot_cool = self.health * 50 + 500
            self.shot_time = pygame.time.get_ticks()
        
        if self.super_cool + self.super_time < pygame.time.get_ticks():
            random_metamagic = choice(self.metamagic_options)
            if self.health > 15:
                self.metamagic_text = font.render(f"{self.active_metamagic[0]} -> {random_metamagic}", True, WHITE)
                self.active_metamagic = [random_metamagic]
            else:
                self.metamagic_text = font.render(f"+ {random_metamagic}", True, WHITE)
                self.active_metamagic.append(random_metamagic)
            
            self.super_time = pygame.time.get_ticks()
        
        screen.blit(self.metamagic_text, (self.rect.x, self.rect.y - 32))

        if self.health <= 0:
            receive_money(randint(5, 12))
            self.kill()
        
        if self.health > self.max_health:
            self.health = self.max_health

class Shadow(Enemy):
    def __init__(self, pos):
        super().__init__()
        self.image = pygame.Surface((32, 32))
        self.image.fill(BLENDED)
        self.rect = self.image.get_rect(center=pos)
        
        self.name = "The Shadow"
        self.colour = D_GREY
        self.alt_colour = BLACK
        
        self.speed = 0
        self.max_health = self.health = 20
        self.direction = "N"
        self.shot_cool = 800
        self.shot_time = 0
        self.super_cool = 8000
        self.super_time = 0

        self.positions = [(16, 64), (544, 64), (280, 264), (16, 464), (544, 464)]
        
    def update(self):
        if abs(player.rect.x - self.rect.x) > abs(player.rect.y - self.rect.y):
            if player.rect.x > self.rect.x:
                self.direction = "E"
            else:
                self.direction = "W"
        else:
            if player.rect.y > self.rect.y:
                self.direction = "S"
            else:
                self.direction = "N"
        
        if self.super_cool + self.super_time < pygame.time.get_ticks():
            self.image.fill(BG) 
            fight_group.add(Particle(self.rect.center, (randint(4, 12), randint(4, 12)), D_GREY, randint(1, 4), 1))
            fight_group.add(Particle(self.rect.center, (randint(4, 12), randint(4, 12)), D_GREY, randint(1, 4), 1))
            fight_group.add(Particle(self.rect.center, (randint(4, 12), randint(4, 12)), D_GREY, randint(1, 4), 1))
        elif self.shot_cool + self.shot_time < pygame.time.get_ticks():
            fight_group.add(HomingProjectile(self.rect.center, (8, 16), 1, 2, self.direction, BG, target_type=Player, particles=[True, D_ORANGE]))
            if self.health < 10:
                fight_group.add(HomingProjectile(self.rect.center, (8, 16), 1, 2, self.direction, BG, target_type=Player, particles=[True, D_ORANGE], delay=10))
            
            self.shot_time = pygame.time.get_ticks()
        
        if self.super_cool + self.super_time + 2000 < pygame.time.get_ticks():
            self.image.fill(BLENDED)
            self.rect.center = choice(self.positions)
            self.super_time = pygame.time.get_ticks()
        
        if self.health <= 0:
            receive_money(randint(8, 15))
            self.kill()
        
        if self.health > self.max_health:
            self.health = self.max_health
    
    def take_damage(self, damage):
        if self.super_cool + self.super_time < pygame.time.get_ticks():
            pass
        else:
            self.health -= damage

class Ranger(Enemy):
    def __init__(self, pos):
        super().__init__()
        self.image = pygame.Surface((64, 64))
        self.image.fill(D_GREEN)
        self.rect = self.image.get_rect(center=pos)
        
        self.name = "The Ranger"
        self.colour = GREEN
        self.alt_colour = D_CYAN
        
        self.speed = 1
        self.max_health = self.health = 30
        self.direction = "N"
        self.shot_cool = 600
        self.shot_time = 0
        self.super_cool = 2500
        self.super_time = 0
        self.burst_cool = 4000
        self.burst_time = 0

        self.point = (0, 0)
        
    def update(self):
        if abs(player.rect.x - self.rect.x) > abs(player.rect.y - self.rect.y):
            if player.rect.x > self.rect.x:
                if self.rect.x < screen.get_width() - self.rect.w:
                    self.rect.x += self.speed
                    self.direction = "E"
            else:
                if self.rect.x > 0:
                    self.rect.x -= self.speed
                    self.direction = "W"
        else:
            if player.rect.y > self.rect.y:
                if self.rect.y < screen.get_height() - self.rect.h:
                    self.rect.y += self.speed
                    self.direction = "S"
            else:
                if self.rect.y > 48:
                    self.rect.y -= self.speed
                    self.direction = "N"
        
        if self.shot_cool + self.shot_time < pygame.time.get_ticks():
            if self.health > 20:
                fight_group.add(HomingProjectile(self.rect.center, (10, 10), 2, 2, self.direction, CYAN, target_type=self.point, particles=[True, L_CYAN], seeking=True, donthit=(Enemy), speed_mult=3))
            elif self.health > 10:
                fight_group.add(HomingProjectile(self.rect.center, (10, 10), 2, 2, self.direction, CYAN, target_type=self.point, particles=[True, L_CYAN], seeking=True, donthit=(Enemy), speed_mult=3))
                fight_group.add(HomingProjectile(self.rect.center, (10, 10), 2, 2, self.direction, CYAN, target_type=self.point, particles=[True, L_CYAN], seeking=True, delay=10, donthit=(Enemy), speed_mult=3))
            else:
                fight_group.add(HomingProjectile(self.rect.center, (10, 10), 2, 2, self.direction, CYAN, target_type=self.point, particles=[True, L_CYAN], seeking=True, donthit=(Enemy), speed_mult=3))
                fight_group.add(HomingProjectile(self.rect.center, (10, 10), 2, 2, self.direction, CYAN, target_type=self.point, particles=[True, L_CYAN], seeking=True, delay=10, donthit=(Enemy), speed_mult=3))
                fight_group.add(HomingProjectile(self.rect.center, (10, 10), 2, 2, self.direction, CYAN, target_type=self.point, particles=[True, L_CYAN], seeking=True, delay=20, donthit=(Enemy), speed_mult=3))
            self.shot_time = pygame.time.get_ticks()
        
        if self.super_cool + self.super_time < pygame.time.get_ticks():
            self.point = player.rect.center
            self.super_time = pygame.time.get_ticks()
        
        if self.burst_cool + self.burst_time < pygame.time.get_ticks():
            fight_group.add(HomingProjectile(self.rect.center, (10, 10), 1, 1, self.direction, CYAN, target_type=Player, particles=[True, L_CYAN], speed_mult=5))
            fight_group.add(HomingProjectile(self.rect.center, (10, 10), 1, 1, self.direction, CYAN, target_type=Player, delay=10, particles=[True, L_CYAN], speed_mult=5))
            fight_group.add(HomingProjectile(self.rect.center, (10, 10), 1, 1, self.direction, CYAN, target_type=Player, delay=20, particles=[True, L_CYAN], speed_mult=5))
            fight_group.add(HomingProjectile(self.rect.center, (10, 10), 1, 1, self.direction, CYAN, target_type=Player, delay=30, particles=[True, L_CYAN], speed_mult=5))
            self.burst_time = pygame.time.get_ticks()
        
        if self.health <= 0:
            receive_money(randint(8, 15))
            self.kill()
        
        if self.health > self.max_health:
            self.health = self.max_health

class Magnet(Enemy):
    def __init__(self, pos):
        super().__init__()
        self.image = pygame.Surface((64, 64))
        self.image.fill(RED)
        self.rect = self.image.get_rect(center=pos)
        
        self.name = "The Magnet"
        self.colour = RED
        self.alt_colour = CYAN
        
        self.speed = 2
        self.max_health = self.health = 20
        self.direction = "N"
        self.shot_cool = 800
        self.shot_time = 0
        self.super_cool = 10000
        self.super_time = 0

        self.polarisation = 1 # 1 is Red (+), -1 is Blue (-)
        
    def update(self):
        if self.polarisation == 1:
            if abs(player.rect.x - self.rect.x) > abs(player.rect.y - self.rect.y):
                if player.rect.x > self.rect.x:
                    if self.rect.x < screen.get_width() - self.rect.w:
                        self.rect.x += self.speed
                        self.direction = "E"
                else:
                    if self.rect.x > 0:
                        self.rect.x -= self.speed
                        self.direction = "W"
            else:
                if player.rect.y > self.rect.y:
                    if self.rect.y < screen.get_height() - self.rect.h:
                        self.rect.y += self.speed
                        self.direction = "S"
                else:
                    if self.rect.y > 48:
                        self.rect.y -= self.speed
                        self.direction = "N"
        else:
            if abs(player.rect.x - self.rect.x) > abs(player.rect.y - self.rect.y):
                if player.rect.x < self.rect.x:
                    if self.rect.x < screen.get_width() - self.rect.w:
                        self.rect.x += self.speed
                        self.direction = "E"
                else:
                    if self.rect.x > 0:
                        self.rect.x -= self.speed
                        self.direction = "W"
            else:
                if player.rect.y < self.rect.y:
                    if self.rect.y < screen.get_height() - self.rect.h:
                        self.rect.y += self.speed
                        self.direction = "S"
                else:
                    if self.rect.y > 48:
                        self.rect.y -= self.speed
                        self.direction = "N"
        
        if self.shot_cool + self.shot_time < pygame.time.get_ticks():
            if self.polarisation == 1:
                fight_group.add(Projectile(self.rect.center, (8, 8), 2, 6, self.direction, D_RED, target_type=Player, particles=[True, D_CYAN]))
                fight_group.add(Projectile(self.rect.center, (8, 8), 2, 6, adjacent_direction(self.direction)[0], D_RED, target_type=Player, particles=[True, D_CYAN]))
                fight_group.add(Projectile(self.rect.center, (8, 8), 2, 6, adjacent_direction(self.direction)[1], D_RED, target_type=Player, particles=[True, D_CYAN]))
            else:
                fight_group.add(HomingProjectile((280, 264), (16, 16), 1, 1, self.direction, L_CYAN, target_type=Player, particles=[True, L_RED], drain=1))
            self.shot_time = pygame.time.get_ticks()
        
        if self.super_cool + self.super_time < pygame.time.get_ticks():
            self.polarisation *= -1
            if self.polarisation == 1:
                self.image.fill(RED)
                self.colour = RED
                self.alt_colour = CYAN
            else:
                self.image.fill(CYAN)
                self.colour = CYAN
                self.alt_colour = RED
            
            self.super_cool = 10000 + randint(-5000, 5000)
            self.super_time = pygame.time.get_ticks()
        
        if self.health <= 0:
            receive_money(randint(8, 15))
            self.kill()
        
        if self.health > self.max_health:
            self.health = self.max_health
    
    def take_damage(self, damage):
        if self.polarisation == -1:
            pass
        else:
            self.health -= damage

class Decayed(Enemy):
    def __init__(self, pos):
        super().__init__()
        self.image = pygame.Surface((24, 24))
        self.image.fill(D_GREEN)
        self.rect = self.image.get_rect(center=pos)
        
        self.name = "The Decayed"
        self.colour = D_PURPLE
        self.alt_colour = D_GREEN
        
        self.speed = 1
        self.max_health = self.health = 30
        self.direction = "N"
        self.shot_cool = 1500
        self.shot_time = 0
        self.super_cool = 2000
        self.super_time = 0
        
    def update(self):
        if abs(player.rect.x - self.rect.x) > abs(player.rect.y - self.rect.y):
            if player.rect.x > self.rect.x:
                if self.rect.x < screen.get_width() - self.rect.w:
                    self.rect.x += self.speed
                    self.direction = "E"
            else:
                if self.rect.x > 0:
                    self.rect.x -= self.speed
                    self.direction = "W"
        else:
            if player.rect.y > self.rect.y:
                if self.rect.y < screen.get_height() - self.rect.h:
                    self.rect.y += self.speed
                    self.direction = "S"
            else:
                if self.rect.y > 48:
                    self.rect.y -= self.speed
                    self.direction = "N"
        
        if self.shot_cool + self.shot_time < pygame.time.get_ticks():
            fight_group.add(HomingProjectile((8, 56), (8, 8), 2, 2, "SE", PURPLE, target_type=(Player, Enemy), particles=[True, D_PURPLE], speed_mult=1.5))
            if self.health <= 15: fight_group.add(HomingProjectile((552, 472), (8, 8), 2, 2, "NW", PURPLE, target_type=(Player, Enemy), particles=[True, D_PURPLE], speed_mult=1.5))
            self.shot_time = pygame.time.get_ticks()
        
        if self.super_cool + self.super_time < pygame.time.get_ticks():
            self.health -= 1
            self.super_time = pygame.time.get_ticks()
        
        if self.health <= 0:
            receive_money(randint(8, 15))
            self.kill()
        
        if self.health > self.max_health:
            self.health = self.max_health
    
    def test_invuln(self):
        return False
        
    def take_damage(self, damage):
        player.take_damage(damage)

class Zombie(Enemy):
    def __init__(self, pos):
        super().__init__()
        self.image = pygame.Surface((40, 40))
        self.image.fill(D_GREEN)
        self.rect = self.image.get_rect(center=pos)
        
        self.name = "Zombie Adventurer"
        self.colour = D_GREEN
        self.alt_colour = GREEN
        
        self.speed = 1
        self.max_health = self.health = 30
        self.direction = "N"
        self.shot_cool = 300
        self.shot_time = 0
        self.super_cool = 2000
        self.super_time = 0
        self.ult_used = False
        self.ult_time = 0
        self.ult_duration = 5000
        
    def update(self):
        if abs(player.rect.x - self.rect.x) > abs(player.rect.y - self.rect.y):
            if player.rect.x > self.rect.x:
                if self.rect.x < screen.get_width() - self.rect.w:
                    self.rect.x += self.speed
                    self.direction = "E"
            else:
                if self.rect.x > 0:
                    self.rect.x -= self.speed
                    self.direction = "W"
        else:
            if player.rect.y > self.rect.y:
                if self.rect.y < screen.get_height() - self.rect.h:
                    self.rect.y += self.speed
                    self.direction = "S"
            else:
                if self.rect.y > 48:
                    self.rect.y -= self.speed
                    self.direction = "N"
        
        if self.shot_cool + self.shot_time < pygame.time.get_ticks():
            fight_group.add(Projectile(self.rect.center, (8, 16), 1, 16, self.direction, GREEN, target_type=Player, particles=[True, D_GREEN], destructive=True))
            self.shot_time = pygame.time.get_ticks()
        
        if self.super_cool + self.super_time < pygame.time.get_ticks():
            fight_group.add(Projectile(self.rect.center, (108, 24), 2, 2, self.direction, YELLOW, target_type=Player, particles=[False, YELLOW], destructive=True))
            self.super_time = pygame.time.get_ticks()
        
        if self.health <= 8 and not self.ult_used:
            self.health = self.max_health
            self.ult_time = pygame.time.get_ticks()
            self.ult_used = True
        
        if self.ult_time + self.ult_duration >= pygame.time.get_ticks() and self.ult_used:
            self.health = self.max_health
            fight_group.add(Particle(self.rect.center, (4, 4), WHITE, 1, 3), Particle(self.rect.center, (4, 4), WHITE, 2, 3), Particle(self.rect.center, (4, 4), WHITE, 3, 3), Particle(self.rect.center, (4, 4), WHITE, 4, 3))
        
        if self.health <= 0:
            receive_money(randint(20, 30))
            self.kill()
        
        if self.health > self.max_health:
            self.health = self.max_health

class Jester(Enemy):
    def __init__(self, pos):
        super().__init__()
        self.image = pygame.Surface((64, 64))
        self.image.fill(RED)
        self.rect = self.image.get_rect(center=pos)
        
        self.name = "The Jester"
        self.colour = RED
        self.alt_colour = WHITE
        
        self.speed = 3
        self.max_health = self.health = 30
        self.direction = "N"
        self.shot_cool = 2000
        self.shot_time = 0
        self.super_cool = 12000
        self.super_time = 0
        
    def update(self):
        if abs(player.rect.x - self.rect.x) > abs(player.rect.y - self.rect.y):
            if player.rect.x > self.rect.x:
                if self.rect.x < screen.get_width() - self.rect.w:
                    self.rect.x += self.speed
                    self.direction = "E"
            else:
                if self.rect.x > 0:
                    self.rect.x -= self.speed
                    self.direction = "W"
        else:
            if player.rect.y > self.rect.y:
                if self.rect.y < screen.get_height() - self.rect.h:
                    self.rect.y += self.speed
                    self.direction = "S"
            else:
                if self.rect.y > 48:
                    self.rect.y -= self.speed
                    self.direction = "N"
        
        if self.shot_cool + self.shot_time < pygame.time.get_ticks():
            fight_group.add(BouncingProjectile(self.rect.center, (32, 32), 1, 12, self.direction, RED, target_type=Player, bounces=10, particles=[True, WHITE]))
            self.shot_time = pygame.time.get_ticks()
        
        if self.super_cool + self.super_time < pygame.time.get_ticks():
            rand_num = randint(0, 30)
            rand_range = list(range(rand_num * 16 + 8, rand_num * 16 + 88))
            for i in range(8,560,16):
                if not i in rand_range: fight_group.add(Projectile((i, 456), (12, 48), 1, 32, "N", YELLOW, target_type=Player, particles=[True, WHITE], delay=i))
            self.super_time = pygame.time.get_ticks()
        
        if self.health <= 0:
            receive_money(randint(10, 18))
            self.kill()
        
        if self.health > self.max_health:
            self.health = self.max_health

class Illusionist(Enemy):
    def __init__(self, pos):
        super().__init__()
        self.image = pygame.Surface((24, 24))
        self.image.fill(WHITE)
        self.rect = self.image.get_rect(center=pos)
        
        self.name = "The Illusionist"
        self.colour = WHITE
        self.alt_colour = L_GREY
        
        self.speed = 2
        self.max_health = self.health = 25
        self.direction = "N"
        self.shot_cool = 1200
        self.shot_time = 0
        self.super_cool = 0
        self.super_time = 0
        
    def update(self):
        if abs(player.rect.x - self.rect.x) > abs(player.rect.y - self.rect.y):
            if player.rect.x > self.rect.x:
                if self.rect.x < screen.get_width() - self.rect.w:
                    self.rect.x += self.speed
                    self.direction = "E"
            else:
                if self.rect.x > 0:
                    self.rect.x -= self.speed
                    self.direction = "W"
        else:
            if player.rect.y > self.rect.y:
                if self.rect.y < screen.get_height() - self.rect.h:
                    self.rect.y += self.speed
                    self.direction = "S"
            else:
                if self.rect.y > 48:
                    self.rect.y -= self.speed
                    self.direction = "N"
        
        if self.speed == 2:
            if self.shot_cool + self.shot_time < pygame.time.get_ticks():
                fight_group.add(BouncingProjectile(self.rect.center, (8, 8), 1, 8, self.direction, WHITE, target_type=Player, bounces=1, particles=[False, WHITE]))
                fight_group.add(BouncingProjectile(self.rect.center, (8, 8), 1, 8, inverse_direction(self.direction), WHITE, target_type=Player, bounces=1, particles=[False, WHITE]))
                self.shot_time = pygame.time.get_ticks()
        else:
            if self.shot_cool + self.shot_time < pygame.time.get_ticks():
                rand_dir = choice(["N", "NE", "E", "SE", "S", "SW", "W", "NW"])
                fight_group.add(BouncingProjectile((280, 264), (8, 8), 1, 8, rand_dir, WHITE, target_type=Player, bounces=1, particles=[False, WHITE]))
                fight_group.add(BouncingProjectile((280, 264), (8, 8), 1, 8, inverse_direction(rand_dir), WHITE, target_type=Player, bounces=1, particles=[False, WHITE]))
                self.shot_time = pygame.time.get_ticks()
        
        if self.health <= 0:
            receive_money(randint(10, 18))
            self.kill()
        
        if self.health > self.max_health:
            self.health = self.max_health
    
    def take_damage(self, damage):
        self.health -= damage
        if self.speed == 2:
            pos_opt = []
            for i in range(4):
                part_pos = (randint(48, 512), randint(96, 432))
                pos_opt.append(part_pos)
                fight_group.add(ParticleEmitter(part_pos, (4, 4), WHITE, 8, 1000))
            chosen = choice(pos_opt)
            self.rect.center = chosen
            for i in range(10):
                fight_group.add(Particle(chosen, (2, 2), RED, 1, 4))
            self.image.fill(BG)
            self.speed = 0
            self.super_time = pygame.time.get_ticks()
        else:
            self.image.fill(WHITE)
            self.speed = 2
    
    def test_invuln(self):
        return False

class Ship(Enemy):
    def __init__(self, pos):
        super().__init__()
        self.image = pygame.Surface((24, 128))
        self.image.fill(D_GREY)
        self.rect = self.image.get_rect(center=pos)
        
        self.name = "The Ship"
        self.colour = D_GREY
        self.alt_colour = BLACK
        
        self.speed = 1
        self.max_health = self.health = 50
        self.direction = "N"
        self.shot_cool = 800
        self.shot_time = 0
        self.super_cool = 3000
        self.super_time = 0
        
    def update(self):
        if player.rect.y > self.rect.y:
            if self.rect.y < screen.get_height() - self.rect.h:
                self.rect.y += self.speed
                self.direction = "S"
        else:
            if self.rect.y > 48:
                self.rect.y -= self.speed
                self.direction = "N"
        
        if self.shot_cool + self.shot_time < pygame.time.get_ticks():
            fight_group.add(Projectile(self.rect.center, (20, 32), 3, 20, "W", RED, target_type=Player, particles=[True, D_RED], seeking=True))
            self.shot_time = pygame.time.get_ticks()
        
        if self.super_cool + self.super_time < pygame.time.get_ticks():
            fight_group.add(BouncingProjectile((self.rect.centerx - 20, self.rect.centery - 64), (12, 12), 1, 12, "NW", PINK, target_type=Player, bounces=3, particles=[True, D_PINK]))
            fight_group.add(BouncingProjectile((self.rect.centerx - 20, self.rect.centery), (12, 12), 1, 12, "W", PINK, target_type=Player, bounces=3, particles=[True, D_PINK]))
            fight_group.add(BouncingProjectile((self.rect.centerx - 20, self.rect.centery + 64), (12, 12), 1, 12, "SW", PINK, target_type=Player, bounces=3, particles=[True, D_PINK]))
            self.super_time = pygame.time.get_ticks()
        
        if self.health <= 0:
            receive_money(randint(10, 18))
            self.kill()
        
        if self.health > self.max_health:
            self.health = self.max_health

class Rogue(Enemy):
    def __init__(self, pos):
        super().__init__()
        self.image = pygame.Surface((36, 36))
        self.image.fill(D_RED)
        self.rect = self.image.get_rect(center=pos)
        
        self.name = "The Rogue"
        self.colour = BLACK
        self.alt_colour = D_RED
        
        self.speed = 2
        self.max_health = self.health = 20
        self.direction = "N"
        self.shot_cool = 1200
        self.shot_time = 0
        self.super_cool = 10000
        self.super_time = 0
        self.dagger_spread = "X"
        
    def update(self):
        if abs(player.rect.x - self.rect.x) > abs(player.rect.y - self.rect.y):
            if player.rect.x > self.rect.x:
                if self.rect.x < screen.get_width() - self.rect.w:
                    self.rect.x += self.speed
                    self.direction = "E"
                    self.dagger_spread = "Y"
            else:
                if self.rect.x > 0:
                    self.rect.x -= self.speed
                    self.direction = "W"
                    self.dagger_spread = "Y"
        else:
            if player.rect.y > self.rect.y:
                if self.rect.y < screen.get_height() - self.rect.h:
                    self.rect.y += self.speed
                    self.direction = "S"
                    self.dagger_spread = "X"
            else:
                if self.rect.y > 48:
                    self.rect.y -= self.speed
                    self.direction = "N"
                    self.dagger_spread = "X"
        
        if self.dagger_spread == "X":
            daggers_pos = [(self.rect.centerx + 32, self.rect.centery), (self.rect.centerx - 32, self.rect.centery)]
        elif self.dagger_spread == "Y":
            daggers_pos = [(self.rect.centerx, self.rect.centery + 32), (self.rect.centerx, self.rect.centery - 32)]

        if self.shot_cool + self.shot_time < pygame.time.get_ticks():
            fight_group.add(Projectile(self.rect.center, (10, 20), 1, 20, self.direction, M_GREY, target_type=Player, particles=[True, BLACK]))
            fight_group.add(Projectile(daggers_pos[0], (10, 20), 1, 20, self.direction, M_GREY, target_type=Player, particles=[True, BLACK]))
            fight_group.add(Projectile(daggers_pos[1], (10, 20), 1, 20, self.direction, M_GREY, target_type=Player, particles=[True, BLACK]))
            if self.health <= 10:
                fight_group.add(Projectile(self.rect.center, (10, 20), 1, 20, self.direction, M_GREY, target_type=Player, particles=[True, BLACK], delay=15))
                fight_group.add(Projectile(daggers_pos[0], (10, 20), 1, 20, self.direction, M_GREY, target_type=Player, particles=[True, BLACK], delay=15))
                fight_group.add(Projectile(daggers_pos[1], (10, 20), 1, 20, self.direction, M_GREY, target_type=Player, particles=[True, BLACK], delay=15))
            self.shot_time = pygame.time.get_ticks()
        
        if self.super_cool + self.super_time < pygame.time.get_ticks():
            direction = randint(1, 8)
            for i in range(randint(5, 10)):
                if direction in [1, 2, 3]: fight_group.add(BouncingProjectile(self.rect.center, (8, 8), 1, 8, "N", RED, target_type=Player, particles=[False, WHITE], bounces=3, delay=i*15))
                if direction in [2, 3, 4]: fight_group.add(BouncingProjectile(self.rect.center, (8, 8), 1, 8, "NE", RED, target_type=Player, particles=[False, WHITE], bounces=3, delay=i*15))
                if direction in [3, 4, 5]: fight_group.add(BouncingProjectile(self.rect.center, (8, 8), 1, 8, "E", RED, target_type=Player, particles=[False, WHITE], bounces=3, delay=i*15))
                if direction in [4, 5, 6]: fight_group.add(BouncingProjectile(self.rect.center, (8, 8), 1, 8, "SE", RED, target_type=Player, particles=[False, WHITE], bounces=3, delay=i*15))
                if direction in [5, 6, 7]: fight_group.add(BouncingProjectile(self.rect.center, (8, 8), 1, 8, "S", RED, target_type=Player, particles=[False, WHITE], bounces=3, delay=i*15))
                if direction in [6, 7, 8]: fight_group.add(BouncingProjectile(self.rect.center, (8, 8), 1, 8, "SW", RED, target_type=Player, particles=[False, WHITE], bounces=3, delay=i*15))
                if direction in [7, 8, 1]: fight_group.add(BouncingProjectile(self.rect.center, (8, 8), 1, 8, "W", RED, target_type=Player, particles=[False, WHITE], bounces=3, delay=i*15))
                if direction in [8, 1, 2]: fight_group.add(BouncingProjectile(self.rect.center, (8, 8), 1, 8, "NW", RED, target_type=Player, particles=[False, WHITE], bounces=3, delay=i*15))
                direction = randint(1, 8)
            self.super_time = pygame.time.get_ticks()
        
        if self.health <= 0:
            receive_money(randint(10, 18))
            self.kill()
        
        if self.health > self.max_health:
            self.health = self.max_health
    
    def test_invuln(self):
        return False

    def take_damage(self, damage):
        if uniform(0, 1) > 0.8 - (self.health/self.max_health): self.health -= damage

class GameMaster(Enemy):
    def __init__(self, pos):
        super().__init__()
        self.image = pygame.Surface((48, 48))
        self.image.fill(L_RED)
        self.rect = self.image.get_rect(center=pos)
        
        self.name = "The Game Master"
        self.colour = L_RED
        self.alt_colour = BLACK
        
        self.speed = 2
        self.max_health = self.health = 100
        self.direction = "N"
        self.shot_cool = 800
        self.shot_time = 0
        self.super_cool = 3000
        self.super_time = 0
        self.game_duration = 25000
        self.game_phase_time = 35000
        self.game_time = 0
        self.games = ["V-ship", "H-ship", "Bull", "Splitting Bull", "Double Bull", "V-path", "H-path"]
        self.game = "V-ship"
        self.ran_dir = 20
        
    def update(self):
        if self.game == "V-ship":
            if player.rect.x > self.rect.x:
                if self.rect.x < screen.get_width() - self.rect.w:
                    self.rect.x += self.speed
                    self.direction = "E"
            else:
                if self.rect.x > 0:
                    self.rect.x -= self.speed
                    self.direction = "W"
        if self.game == "H-ship":
            if player.rect.y > self.rect.y:
                if self.rect.y < screen.get_height() - self.rect.h:
                    self.rect.y += self.speed
                    self.direction = "S"
            else:
                if self.rect.y > 48:
                    self.rect.y -= self.speed
                    self.direction = "N"
        
        if self.game == "V-path":
            if abs(self.ran_dir) > 10:
                self.ran_dir += randint(-1, 1)
            else:
                self.ran_dir = choice([15, -15])
            
            if self.ran_dir > 25:
                self.ran_dir = -15
            if self.ran_dir < -25:
                self.ran_dir = 15
            
            if self.ran_dir > 0:
                if self.rect.x < screen.get_width() - self.rect.w - 16:
                    self.rect.x += self.speed
                    self.direction = "E"
            else:
                if self.rect.x > 16:
                    self.rect.x -= self.speed
                    self.direction = "W"

        if self.game == "H-path":
            if abs(self.ran_dir) > 10:
                self.ran_dir += randint(-1, 1)
            else:
                self.ran_dir = choice([15, -15])
            
            if self.ran_dir > 25:
                self.ran_dir = 20
            if self.ran_dir < -25:
                self.ran_dir = -20
            
            if self.ran_dir > 0:
                if self.rect.y < screen.get_height() - self.rect.w - 16:
                    self.rect.y += self.speed
                    self.direction = "S"
            else:
                if self.rect.y > 64:
                    self.rect.y -= self.speed
                    self.direction = "N"

        if self.game in ["Bull", "Splitting Bull", "Double Bull"]:
            if abs(player.rect.y - self.rect.y) > 64:
                if player.rect.y > self.rect.y:
                    self.direction = "S"
                else:
                    self.direction = "N"
            if abs(player.rect.x - self.rect.x) > 64:
                if player.rect.x > self.rect.x:
                    self.direction += "E"
                else:
                    self.direction += "W"
        
        if self.game_duration + self.game_time > pygame.time.get_ticks():
            if self.game == "V-ship":
                if self.shot_cool + self.shot_time < pygame.time.get_ticks():
                    fight_group.add(Projectile(self.rect.center, (4, 6), 1, 12, "S", ORANGE, target_type=Player, particles=[False, L_ORANGE]))
                    self.shot_cool = 150
                    self.shot_time = pygame.time.get_ticks()

                if self.super_cool + self.super_time < pygame.time.get_ticks():
                    fight_group.add(Projectile(self.rect.center, (24, 24), 3, 4, "SW", YELLOW, target_type=Player, particles=[None, WHITE]))
                    fight_group.add(Projectile(self.rect.center, (24, 24), 3, 4, "S", YELLOW, target_type=Player, particles=[None, WHITE]))
                    fight_group.add(Projectile(self.rect.center, (24, 24), 3, 4, "SE", YELLOW, target_type=Player, particles=[None, WHITE]))
                    self.super_cool = 2500
                    self.super_time = pygame.time.get_ticks()
            
            if self.game == "H-ship":
                if self.shot_cool + self.shot_time < pygame.time.get_ticks():
                    fight_group.add(Projectile(self.rect.center, (4, 6), 1, 12, "W", ORANGE, target_type=Player, particles=[False, L_ORANGE]))
                    self.shot_cool = 150
                    self.shot_time = pygame.time.get_ticks()

                if self.super_cool + self.super_time < pygame.time.get_ticks():
                    fight_group.add(Projectile(self.rect.center, (24, 24), 3, 4, "NW", YELLOW, target_type=Player, particles=[None, WHITE]))
                    fight_group.add(Projectile(self.rect.center, (24, 24), 3, 4, "W", YELLOW, target_type=Player, particles=[None, WHITE]))
                    fight_group.add(Projectile(self.rect.center, (24, 24), 3, 4, "SW", YELLOW, target_type=Player, particles=[None, WHITE]))
                    self.super_cool = 2500
                    self.super_time = pygame.time.get_ticks()
            
            if self.game == "Bull":
                if self.shot_cool + self.shot_time < pygame.time.get_ticks():
                    self.rect.center = (choice([randint(24, 64), randint(496, 536)]), choice([randint(64, 104), randint(416, 456)]))
                    fight_group.add(HomingProjectile(self.rect.center, (8, 8), 1, 2, self.direction, L_RED, target_type=Player, particles=[True, WHITE], delay=20, destructive=True, termination_time=1500))
                    self.shot_cool = 750
                    self.shot_time = pygame.time.get_ticks()
            
            if self.game == "Splitting Bull":
                if self.shot_cool + self.shot_time < pygame.time.get_ticks():
                    self.rect.center = (choice([randint(24, 64), randint(496, 536)]), choice([randint(64, 104), randint(416, 456)]))
                    fight_group.add(HomingProjectile(self.rect.center, (8, 8), 1, 2, self.direction, L_RED, target_type=Player, particles=[True, WHITE], delay=20, destructive=True, termination_time=1800, split=True))
                    self.shot_cool = 1200
                    self.shot_time = pygame.time.get_ticks()
            
            if self.game == "Double Bull":
                if self.shot_cool + self.shot_time < pygame.time.get_ticks():
                    self.rect.center = (choice([randint(24, 64), randint(496, 536)]), choice([randint(64, 104), randint(416, 456)]))
                    fight_group.add(HomingProjectile(self.rect.center, (8, 8), 1, 2, self.direction, L_RED, target_type=Player, particles=[True, WHITE], delay=20, destructive=True, termination_time=1500))
                    fight_group.add(HomingProjectile(self.rect.center, (8, 8), 1, 3, self.direction, L_RED, target_type=Player, particles=[True, WHITE], delay=60, destructive=True, termination_time=1000))
                    self.shot_cool = 1200
                    self.shot_time = pygame.time.get_ticks()
            
            if self.game == "V-path":
                if self.shot_cool + self.shot_time < pygame.time.get_ticks():
                    fight_group.add(Projectile((self.rect.left//2 - 32, self.rect.centery), (self.rect.left, 4), 1, 1, "S", RED, target_type=Player, particles=[False, WHITE], destructive=True))
                    fight_group.add(Projectile(((self.rect.right + 560)//2 + 32, self.rect.centery), (560 - self.rect.right, 4), 1, 1, "S", RED, target_type=Player, particles=[False, WHITE], destructive=True))
                    self.shot_cool = 50
                    self.shot_time = pygame.time.get_ticks()
            
            if self.game == "H-path":
                if self.shot_cool + self.shot_time < pygame.time.get_ticks():
                    fight_group.add(Projectile((self.rect.centerx, self.rect.top//2 + 8), (self.rect.top - 56, 4), 1, 1, "W", RED, target_type=Player, particles=[False, WHITE], destructive=True))
                    fight_group.add(Projectile((self.rect.centerx, (self.rect.bottom + 480)//2 + 48), (512 - self.rect.bottom, 4), 1, 1, "W", RED, target_type=Player, particles=[False, WHITE], destructive=True))
                    self.shot_cool = 50
                    self.shot_time = pygame.time.get_ticks()
        
        if self.game_phase_time + self.game_time < pygame.time.get_ticks():
            self.game = choice(self.games)
            if self.game in ["V-ship", "V-path"]:
                self.rect.center = (280, 100)
            if self.game in ["H-ship", "H-path"]:
                self.rect.center = (520, 240)
            if self.game in ["V-path", "H-path"]:
                player.shrink(32000)
            self.game_time = pygame.time.get_ticks()
        
        if self.health <= 0:
            receive_money(randint(25, 35))
            self.kill()
        
        if self.health > self.max_health:
            self.health = self.max_health
    
    def take_damage(self, damage):
        if self.game_duration + self.game_time < pygame.time.get_ticks():
            self.health -= damage

class Rubble(Enemy):
    def __init__(self, pos):
        super().__init__()
        self.image = pygame.Surface((36, 36))
        self.image.fill(D_ORANGE)
        self.rect = self.image.get_rect(center=pos)
        
        self.name = "The Rubble"
        self.colour = D_ORANGE
        self.alt_colour = M_GREY
        
        self.speed = 1
        self.max_health = self.health = 100
        self.direction = "N"
        self.shot_cool = 5000
        self.shot_time = 0
        self.super_cool = 20000
        self.super_time = 0

        self.walls_dir = "N"
        
    def update(self):
        if abs(player.rect.x - self.rect.x) > abs(player.rect.y - self.rect.y):
            if player.rect.x > self.rect.x:
                if self.rect.x < screen.get_width() - self.rect.w:
                    self.rect.x += self.speed
                    self.direction = "E"
                    if 0 < player.rect.x - self.rect.x < 32:
                        player.rect.x = 544
                        player.take_damage(1)
            else:
                if self.rect.x > 0:
                    self.rect.x -= self.speed
                    self.direction = "W"
                    if 0 < self.rect.x - player.rect.x < 32:
                        player.rect.x = 16
                        player.take_damage(1)
        else:
            if player.rect.y > self.rect.y:
                if self.rect.y < screen.get_height() - self.rect.h:
                    self.rect.y += self.speed
                    self.direction = "S"
                    if 0 < player.rect.y - self.rect.y < 32:
                        player.rect.y = 464
                        player.take_damage(1)
            else:
                if self.rect.y > 48:
                    self.rect.y -= self.speed
                    self.direction = "N"
                    if 0 < self.rect.y - player.rect.y < 32:
                        player.rect.y = 64
                        player.take_damage(1)

        if self.shot_cool + self.shot_time < pygame.time.get_ticks():
            for i in range(min(int(self.max_health/max(0, self.health)), 6)):
                if self.walls_dir == "N":
                    fight_group.add(Projectile((choice([140, 420]), 470), (280, 30), 2, 4, "N", D_GREY, target_type=Player, particles=[False, WHITE], delay=40*i, destructive=True, evasion_resist=1))
                elif self.walls_dir == "S":
                    fight_group.add(Projectile((choice([140, 420]), 58), (280, 30), 2, 4, "S", D_GREY, target_type=Player, particles=[False, WHITE], delay=40*i, destructive=True, evasion_resist=1))
                elif self.walls_dir == "E":
                    fight_group.add(Projectile((10, choice([158, 372])), (216, 30), 2, 4, "E", D_GREY, target_type=Player, particles=[False, WHITE], delay=40*i, destructive=True, evasion_resist=1))
                elif self.walls_dir == "W":
                    fight_group.add(Projectile((550, choice([158, 372])), (216, 30), 2, 4, "W", D_GREY, target_type=Player, particles=[False, WHITE], delay=40*i, destructive=True, evasion_resist=1))
            self.shot_time = pygame.time.get_ticks()
        
        if self.super_cool + self.super_time < pygame.time.get_ticks():
            self.walls_dir = choice(["N", "S", "E", "W"])
            self.super_time = pygame.time.get_ticks()
        
        if self.health <= 0:
            receive_money(randint(12, 20))
            self.kill()
        
        if self.health > self.max_health:
            self.health = self.max_health

class Singe(Enemy):
    def __init__(self, pos):
        super().__init__()
        self.image = pygame.Surface((48, 48))
        self.image.fill(RED)
        self.rect = self.image.get_rect(center=pos)
        
        self.name = "The Singe"
        self.colour = RED
        self.alt_colour = D_RED
        
        self.speed = 3
        self.max_health = self.health = 30
        self.direction = "N"
        self.shot_cool = 3000
        self.shot_time = 0
        self.super_cool = 5000
        self.super_time = 0
        
    def update(self):
        if abs(player.rect.x - self.rect.x) > abs(player.rect.y - self.rect.y):
            if player.rect.x > self.rect.x:
                if self.rect.x < screen.get_width() - self.rect.w:
                    self.rect.x += self.speed
                    self.direction = "E"
            else:
                if self.rect.x > 0:
                    self.rect.x -= self.speed
                    self.direction = "W"
        else:
            if player.rect.y > self.rect.y:
                if self.rect.y < screen.get_height() - self.rect.h:
                    self.rect.y += self.speed
                    self.direction = "S"
            else:
                if self.rect.y > 48:
                    self.rect.y -= self.speed
                    self.direction = "N"
        
        if self.shot_cool + self.shot_time < pygame.time.get_ticks():
            fight_group.add(Projectile(self.rect.center, (64, 64), 5, 2, self.direction, RED, target_type=Player, particles=[True, ORANGE], destructive=True))
            self.shot_time = pygame.time.get_ticks()
        
        if self.super_cool + self.super_time < pygame.time.get_ticks():
            fight_group.add(Turret(self.rect.center, ORANGE, (16, 16), 500, 4000, (8, 8), 1, 20, "ci", RED, ppart=[True, ORANGE], pdest=True))
            self.super_time = pygame.time.get_ticks()
        
        if self.health <= 0:
            receive_money(randint(12, 20))
            self.kill()
        
        if self.health > self.max_health:
            self.health = self.max_health

class Tide(Enemy):
    def __init__(self, pos):
        super().__init__()
        self.image = pygame.Surface((32, 32))
        self.image.fill(L_CYAN)
        self.rect = self.image.get_rect(center=pos)
        
        self.name = "The Tide"
        self.colour = L_CYAN
        self.alt_colour = BLUE
        
        self.speed = 2
        self.max_health = self.health = 50
        self.direction = "N"
        self.shot_cool = 600
        self.shot_time = 0
        self.super_cool = 8000
        self.super_time = 0

        self.whirlpool = "N"
        
    def update(self):
        if abs(player.rect.x - self.rect.x) > abs(player.rect.y - self.rect.y):
            if player.rect.x > self.rect.x:
                if self.rect.x < screen.get_width() - self.rect.w:
                    self.rect.x += self.speed
                    self.direction = "E"
            else:
                if self.rect.x > 0:
                    self.rect.x -= self.speed
                    self.direction = "W"
        else:
            if player.rect.y > self.rect.y:
                if self.rect.y < screen.get_height() - self.rect.h:
                    self.rect.y += self.speed
                    self.direction = "S"
            else:
                if self.rect.y > 48:
                    self.rect.y -= self.speed
                    self.direction = "N"
        
        if self.super_cool + self.super_time - 5000 < pygame.time.get_ticks():
            if "N" in self.whirlpool:
                for i in range(1, 561, 16):
                    fight_group.add(Particle((i, randint(49, 128)), (randint(4, 10), randint(2, 5)), choice([L_BLUE, BLUE, D_BLUE, WHITE, CYAN, L_CYAN]), randint(2, 3), 3))
                if self.shot_cool + self.shot_time < pygame.time.get_ticks():
                    fight_group.add(Projectile((randint(1, 560), 470), (16, 16), 1, 6, "N", choice([RED, ORANGE, YELLOW, GREEN, CYAN, BLUE, PURPLE, PINK, WHITE, BLACK]), target_type=Player, particles=[False, WHITE]))
                if player.rect.y > 128:
                    player.rect.y -= 1
                else:
                    player.health -= 5
                    if self.health > 25:
                        self.whirlpool = choice(["N", "S", "E", "W"])
                    else:
                        self.whirlpool = choice(["N", "S"])
                        self.whirlpool += choice(["E", "W"])
                    self.super_time = pygame.time.get_ticks()
            
            if "S" in self.whirlpool:
                for i in range(1, 561, 16):
                    fight_group.add(Particle((i, randint(400, 480)), (randint(4, 10), randint(2, 5)), choice([L_BLUE, BLUE, D_BLUE, WHITE, CYAN, L_CYAN]), choice([1, 4]), 3))
                if self.shot_cool + self.shot_time < pygame.time.get_ticks():
                    fight_group.add(Projectile((randint(1, 560), 58), (16, 16), 1, 6, "S", choice([RED, ORANGE, YELLOW, GREEN, CYAN, BLUE, PURPLE, PINK, WHITE, BLACK]), target_type=Player, particles=[False, WHITE]))
                if player.rect.y < 400:
                    player.rect.y += 1
                else:
                    player.health -= 5
                    if self.health > 25:
                        self.whirlpool = choice(["N", "S", "E", "W"])
                    else:
                        self.whirlpool = choice(["N", "S"])
                        self.whirlpool += choice(["E", "W"])
                    self.super_time = pygame.time.get_ticks()

            if "E" in self.whirlpool:
                for i in range(49, 481, 16):
                    fight_group.add(Particle((randint(480, 560), i), (randint(4, 10), randint(2, 5)), choice([L_BLUE, BLUE, D_BLUE, WHITE, CYAN, L_CYAN]), randint(1, 2), 3))
                if self.shot_cool + self.shot_time < pygame.time.get_ticks():
                    fight_group.add(Projectile((10, randint(49, 480)), (16, 16), 1, 6, "E", choice([RED, ORANGE, YELLOW, GREEN, CYAN, BLUE, PURPLE, PINK, WHITE, BLACK]), target_type=Player, particles=[False, WHITE]))
                if player.rect.x < 480:
                    player.rect.x += 1
                else:
                    player.health -= 5
                    if self.health > 25:
                        self.whirlpool = choice(["N", "S", "E", "W"])
                    else:
                        self.whirlpool = choice(["N", "S"])
                        self.whirlpool += choice(["E", "W"])
                    self.super_time = pygame.time.get_ticks()

            if "W" in self.whirlpool:
                for i in range(49, 481, 16):
                    fight_group.add(Particle((randint(1, 80), i), (randint(4, 10), randint(2, 5)), choice([L_BLUE, BLUE, D_BLUE, WHITE, CYAN, L_CYAN]), randint(3, 4), 3))
                if self.shot_cool + self.shot_time < pygame.time.get_ticks():
                    fight_group.add(Projectile((550, randint(49, 480)), (16, 16), 1, 6, "W", choice([RED, ORANGE, YELLOW, GREEN, CYAN, BLUE, PURPLE, PINK, WHITE, BLACK]), target_type=Player, particles=[False, WHITE]))
                if player.rect.x > 80:
                    player.rect.x -= 1
                else:
                    player.health -= 5
                    if self.health > 25:
                        self.whirlpool = choice(["N", "S", "E", "W"])
                    else:
                        self.whirlpool = choice(["N", "S"])
                        self.whirlpool += choice(["E", "W"])
                    self.super_time = pygame.time.get_ticks()
            
            if self.shot_cool + self.shot_time < pygame.time.get_ticks():
                self.shot_time = pygame.time.get_ticks()
                self.shot_cool = 200 + (self.health/self.max_health) * 400
        
        if self.super_cool + self.super_time < pygame.time.get_ticks():
            if self.health > 25:
                self.whirlpool = choice(["N", "S", "E", "W"])
            else:
                self.whirlpool = choice(["N", "S"])
                self.whirlpool += choice(["E", "W"])
            self.super_time = pygame.time.get_ticks()
        
        if self.health <= 0:
            receive_money(randint(12, 20))
            self.kill()
        
        if self.health > self.max_health:
            self.health = self.max_health

class Tempest(Enemy):
    def __init__(self, pos):
        super().__init__()
        self.image = pygame.Surface((36, 36))
        self.image.fill(WHITE)
        self.rect = self.image.get_rect(center=pos)
        
        self.name = "The Tempest"
        self.colour = WHITE
        self.alt_colour = L_BLUE
        
        self.speed = 3
        self.max_health = self.health = 50
        self.direction = "N"
        self.shot_cool = 800
        self.shot_time = 0
        self.super_cool = 12000
        self.super_time = 0
        
    def update(self):
        if abs(player.rect.x - self.rect.x) > abs(player.rect.y - self.rect.y):
            if player.rect.x > self.rect.x:
                if self.rect.x < screen.get_width() - self.rect.w:
                    self.rect.x += self.speed
                    self.direction = "E"
            else:
                if self.rect.x > 0:
                    self.rect.x -= self.speed
                    self.direction = "W"
        else:
            if player.rect.y > self.rect.y:
                if self.rect.y < screen.get_height() - self.rect.h:
                    self.rect.y += self.speed
                    self.direction = "S"
            else:
                if self.rect.y > 48:
                    self.rect.y -= self.speed
                    self.direction = "N"
        
        if self.shot_cool + self.shot_time < pygame.time.get_ticks():
            fight_group.add(HomingProjectile(self.rect.center, (12, 12), 2, 1, self.direction, WHITE, target_type=Player, particles=[True, L_GREY]))
            self.shot_time = pygame.time.get_ticks()
        
        if self.super_cool + self.super_time < pygame.time.get_ticks():
            player.rect.center = (randint(16, 544), randint(64, 464))
            fight_group.add(Fadebox(WHITE, speed=2), layer=100)
            self.super_time = pygame.time.get_ticks()
        
        if self.health <= 0:
            receive_money(randint(12, 20))
            self.kill()
        
        if self.health > self.max_health:
            self.health = self.max_health

class Titan(Enemy):
    def __init__(self, pos):
        super().__init__()
        self.image = pygame.Surface((120, 320))
        self.image.fill(BLACK)
        self.rect = self.image.get_rect(center=pos)
        
        self.name = "The Elemental Titan"
        self.colour = BLUE
        self.alt_colour = ORANGE
        
        self.speed = 1
        self.max_health = self.health = 200
        self.direction = "N"
        self.shot_cool = 8000
        self.shot_time = 0
        self.super_cool = 60000
        self.super_time = 0
        self.quake_cool = 15000
        self.quake_time = 500
        self.wildfire_cool = 12000
        self.wildfire_time = 1000
        self.tsunami_cool = 15000
        self.tsunami_time = 1500
        self.tornado_cool = 20000
        self.tornado_time = 2000

        self.tsunami_points = []
        self.tsu_set = False
        
    def update(self):
        if player.rect.x > self.rect.x:
            if self.rect.x < screen.get_width() - self.rect.w:
                self.rect.x += self.speed
                self.direction = "E"
        else:
            if self.rect.x > 0:
                self.rect.x -= self.speed
                self.direction = "W"
        
        player.rect.y = 480 - (player.rect.h)
        
        if self.shot_cool + self.shot_time < pygame.time.get_ticks():
            player.shot_time += 1000
            player.super_time += 1000
            player.health -= 1
            self.shot_time = pygame.time.get_ticks()
        
        if self.super_cool + self.super_time < pygame.time.get_ticks():
            self.shot_cool /= 2
            self.quake_cool /= 2
            self.wildfire_cool /= 2
            self.tsunami_cool /= 2
            self.tornado_cool /= 2
            self.super_time = pygame.time.get_ticks()
        
        if self.quake_cool + self.quake_time < pygame.time.get_ticks():
            for i in range(33, 528, 64):
                fight_group.add(Projectile((i + randint(-32, 32), 496), (16, 64), 3, 16, "N", D_GREY, target_type=Player, particles=[False, WHITE], delay=i//uniform(0.5, 3), destructive=True))
            self.quake_time = pygame.time.get_ticks()
        
        if self.wildfire_cool + self.wildfire_time < pygame.time.get_ticks():
            for i in range(1, 560, 48):
                fight_group.add(Projectile((i, 52), (48, 32), 2, 2, "S", RED, target_type=Player, particles=[True, ORANGE]))
            self.wildfire_time = pygame.time.get_ticks()
        
        if self.tsunami_cool + self.tsunami_time < pygame.time.get_ticks() and not self.tsu_set:
            for i in range(0, 10):
                if randint(0, 2):
                    self.tsunami_points.append(i*60)
                    fight_group.add(ParticleEmitter((i*60, 80), (2, 3), BLUE, 4, 1200, 0.3))
            self.tsu_set = True
        
        if self.tsunami_cool + self.tsunami_time + 1500 < pygame.time.get_ticks():
            for i in self.tsunami_points:
                fight_group.add(Projectile((i, -180), (56, 500), 3, 24, "S", BLUE, target_type=Player, particles=[False, ORANGE], destructive=True))
            self.tsunami_time = pygame.time.get_ticks()
            self.tsu_set = False
            self.tsunami_points = []
        
        if self.tornado_cool + self.tornado_time < pygame.time.get_ticks():
            fight_group.add(Fadebox(WHITE), layer=5)
            self.tornado_time = pygame.time.get_ticks()
        
        if self.health <= 0:
            receive_money(100)
            self.kill()
        
        if self.health > self.max_health:
            self.health = self.max_health

# Weapon Classes
class Projectile(pygame.sprite.Sprite):
    def __init__(self, pos, size, damage, speed, direction, colour, target_type=Enemy, particles=[True, WHITE], seeking=False, delay=0, drain=0, alpha=255, destructive=False, evasion_resist=0, mark=0): # Particles list is 'particles enabled' then 'particle colour'
        super().__init__()
        self.size = list(size)
        if self.size[0] < 1: self.size[0] = 1
        if self.size[1] < 1: self.size[1] = 1
        self.image = pygame.Surface(self.size)
        if direction in ["W", "E"]:
            self.image = pygame.transform.rotate(self.image, 90)
        if direction in ["NE", "SW"]:
            self.image = pygame.transform.rotate(self.image, 45)
        if direction in ["NW", "SE"]:
            self.image = pygame.transform.rotate(self.image, 135)
        self.image.fill(colour)
        self.image.set_alpha(alpha)
        self.rect = self.image.get_rect(center=pos)
        self.damage = damage
        self.speed = speed
        self.direction = direction
        if not direction: self.direction = "N"
        if not speed: self.speed = 1
        self.target_type = target_type
        self.particles = particles[0]
        self.part_colour = particles[1]
        self.seeking = seeking
        self.delay = delay
        self.drain = drain
        self.destructive = destructive
        self.evasion_resist = evasion_resist
        self.mark = mark
        
        if seeking:
            if self.target_type == Player:
                self.target = player.rect.center
            elif self.target_type == Enemy:
                self.target = boss.rect.center
            self.attack_time = pygame.time.get_ticks() + 2000
            self.attacked = False
            fight_group.add(ParticleEmitter(self.target, (4, 4), L_RED, 4, 1000, 3))
        
    def update(self):
        if self.delay <= 0:
            if self.direction == "N":
                self.rect.y -= self.speed
                if self.particles:
                    if randint(1, 2) == 1:
                        fight_group.add(Particle(self.rect.center, (4, 4), self.part_colour, 3, self.speed // 0.75))
                    else:
                        fight_group.add(Particle(self.rect.center, (4, 4), self.part_colour, 2, self.speed // 0.75))
            if self.direction == "E":
                self.rect.x += self.speed
                if self.particles:
                    if randint(1, 2) == 1:
                        fight_group.add(Particle(self.rect.center, (4, 4), self.part_colour, 4, self.speed // 0.75))
                    else:
                        fight_group.add(Particle(self.rect.center, (4, 4), self.part_colour, 3, self.speed // 0.75))
            if self.direction == "S":
                self.rect.y += self.speed
                if self.particles:
                    if randint(1, 2) == 1:
                        fight_group.add(Particle(self.rect.center, (4, 4), self.part_colour, 1, self.speed // 0.75))
                    else:
                        fight_group.add(Particle(self.rect.center, (4, 4), self.part_colour, 4, self.speed // 0.75))
            if self.direction == "W":
                self.rect.x -= self.speed
                if self.particles:
                    if randint(1, 2) == 1:
                        fight_group.add(Particle(self.rect.center, (4, 4), self.part_colour, 2, self.speed // 0.75))
                    else:
                        fight_group.add(Particle(self.rect.center, (4, 4), self.part_colour, 1, self.speed // 0.75))
            if self.direction == "NE":
                self.rect.x += self.speed // 2
                self.rect.y -= self.speed // 2
                if self.particles:
                    fight_group.add(Particle(self.rect.center, (4, 4), self.part_colour, 3, self.speed//0.75))
            if self.direction == "SE":
                self.rect.x += self.speed // 2
                self.rect.y += self.speed // 2
                if self.particles:
                    fight_group.add(Particle(self.rect.center, (4, 4), self.part_colour, 4, self.speed//0.75))
            if self.direction == "SW":
                self.rect.x -= self.speed // 2
                self.rect.y += self.speed // 2
                if self.particles:
                    fight_group.add(Particle(self.rect.center, (4, 4), self.part_colour, 1, self.speed//0.75))
            if self.direction == "NW":
                self.rect.x -= self.speed // 2
                self.rect.y -= self.speed // 2
                if self.particles:
                    fight_group.add(Particle(self.rect.center, (4, 4), self.part_colour, 2, self.speed//0.75))
        
            for sprite in fight_group:
                if isinstance(sprite, Projectile) and sprite.destructive and not self.destructive and self.rect.colliderect(sprite.rect):
                    self.kill()
                    break
                if isinstance(sprite, self.target_type) and self.rect.colliderect(sprite.rect):
                    if isinstance(sprite, Enemy):
                        if sprite.marked_until > pygame.time.get_ticks(): sprite.take_damage(round((self.damage + 1) * 1.3))
                        else: sprite.take_damage(int(self.damage))
                        player.health += self.drain
                        if self.mark: sprite.marked_until = self.mark + pygame.time.get_ticks()
                    else:
                        sprite.take_damage(self.damage, evasion_mod=-self.evasion_resist)
                        boss.health += self.drain
                    self.kill()
                    break
        
            if self.seeking:
                if self.attack_time < pygame.time.get_ticks() and not self.attacked:
                    self.destructive = True
                    self.image = pygame.transform.scale(self.image, (8, 8))
                    self.image.fill(D_RED)
                    self.rect = self.image.get_rect(center=self.target)
                    self.attacked = True
                    self.part_colour = ORANGE
                if self.attack_time < pygame.time.get_ticks():
                    self.image = pygame.transform.scale(self.image, (self.rect.width + 2, self.rect.height + 2))
                    self.rect = self.image.get_rect(center=self.target)
                    fight_group.add(Particle(self.rect.center, (4, 4), self.part_colour, 1, self.speed // 0.75))
                    fight_group.add(Particle(self.rect.center, (4, 4), self.part_colour, 2, self.speed // 0.75))
                    fight_group.add(Particle(self.rect.center, (4, 4), self.part_colour, 3, self.speed // 0.75))
                    fight_group.add(Particle(self.rect.center, (4, 4), self.part_colour, 4, self.speed // 0.75))
                if self.attack_time + 500 < pygame.time.get_ticks():
                    self.kill()
        
            if not self.rect.colliderect(gamescreen_rect) and not self.seeking:
                global score
                if self.target_type == Enemy:
                    score -= self.damage
                if self.target_type == Player:
                    score += self.damage
                self.kill()
        
        if self.delay > 0:
            self.delay -= 1
    
    def abort(self):
        self.kill()

class HomingProjectile(pygame.sprite.Sprite):
    def __init__(self, pos, size, damage, speed, direction, colour, target_type=Enemy, particles=[True, WHITE], seeking=False, delay=0, drain=0, alpha=255, destructive=False, donthit=(), speed_mult=1, resist_evasion=0.2, termination_time=9999999, split=False): # Particles list is 'particles enabled' then 'particle colour'
        super().__init__()
        self.image = self.og_image = pygame.Surface(size)
        if direction in ["W", "E"]:
            self.image = pygame.transform.rotate(self.image, 90)
        if direction in ["NE", "SW"]:
            self.image = pygame.transform.rotate(self.image, 45)
        if direction in ["NW", "SE"]:
            self.image = pygame.transform.rotate(self.image, 135)
        self.image.fill(colour)
        self.image.set_alpha(alpha)
        self.rect = self.image.get_rect(center=pos)
        self.colour = colour
        self.alpha = alpha
        self.damage = damage
        self.speed = speed
        self.direction = direction
        self.target_type = target_type
        self.particles = particles[0]
        self.part_colour = particles[1]
        self.seeking = seeking
        self.delay = delay
        self.drain = drain
        self.dont_hit = donthit
        self.speed_mult = speed_mult
        self.resist_evasion = resist_evasion
        self.termination_time = termination_time
        self.split = split
        self.destructive = destructive
        self.entry_time = pygame.time.get_ticks()
        self.vx = 0
        self.vy = 0
        self.terminal_velocity = (self.speed * 1.8) ** 2 * speed_mult
        self.size = size
        
        if seeking:
            if self.target_type == Player:
                self.target = player.rect.center
            elif self.target_type == Enemy:
                self.target = boss.rect.center
            else:
                self.target = player.rect.center
            self.attack_time = pygame.time.get_ticks() + 2000
            self.attacked = False
            fight_group.add(ParticleEmitter(self.target, (4, 4), L_RED, 4, 1000, 3))
        
    def update(self):
        if self.delay <= 0:
            self.direction = ""
            if self.target_type == Player:
                if player.rect.y < self.rect.y:
                    self.vy -= self.speed / 3 * self.speed_mult
                    self.direction = "N"
                    if self.particles:
                        if randint(1, 2) == 1:
                            fight_group.add(Particle(self.rect.center, (4, 4), self.part_colour, 3, self.speed // 0.75))
                        else:
                            fight_group.add(Particle(self.rect.center, (4, 4), self.part_colour, 2, self.speed // 0.75))
                if player.rect.y > self.rect.y:
                    self.vy += self.speed / 3 * self.speed_mult
                    self.direction = "S"
                    if self.particles:
                        if randint(1, 2) == 1:
                            fight_group.add(Particle(self.rect.center, (4, 4), self.part_colour, 1, self.speed // 0.75))
                        else:
                            fight_group.add(Particle(self.rect.center, (4, 4), self.part_colour, 4, self.speed // 0.75))
                if player.rect.x > self.rect.x:
                    self.vx += self.speed / 3 * self.speed_mult
                    self.direction += "E"
                    if self.particles:
                        if randint(1, 2) == 1:
                            fight_group.add(Particle(self.rect.center, (4, 4), self.part_colour, 4, self.speed // 0.75))
                        else:
                            fight_group.add(Particle(self.rect.center, (4, 4), self.part_colour, 3, self.speed // 0.75))
                if player.rect.x < self.rect.x:
                    self.vx -= self.speed / 3 * self.speed_mult
                    self.direction += "W"
                    if self.particles:
                        if randint(1, 2) == 1:
                            fight_group.add(Particle(self.rect.center, (4, 4), self.part_colour, 2, self.speed // 0.75))
                        else:
                            fight_group.add(Particle(self.rect.center, (4, 4), self.part_colour, 1, self.speed // 0.75))
                            
            elif self.target_type == Enemy:
                if boss.rect.y < self.rect.y:
                    self.vy -= self.speed / 3 * self.speed_mult
                    self.direction = "N"
                    if self.particles:
                        if randint(1, 2) == 1:
                            fight_group.add(Particle(self.rect.center, (4, 4), self.part_colour, 3, self.speed // 0.75))
                        else:
                            fight_group.add(Particle(self.rect.center, (4, 4), self.part_colour, 2, self.speed // 0.75))
                if boss.rect.y > self.rect.y:
                    self.vy += self.speed / 3 * self.speed_mult
                    self.direction = "S"
                    if self.particles:
                        if randint(1, 2) == 1:
                            fight_group.add(Particle(self.rect.center, (4, 4), self.part_colour, 1, self.speed // 0.75))
                        else:
                            fight_group.add(Particle(self.rect.center, (4, 4), self.part_colour, 4, self.speed // 0.75))
                if boss.rect.x > self.rect.x:
                    self.vx += self.speed / 3 * self.speed_mult
                    self.direction += "E"
                    if self.particles:
                        if randint(1, 2) == 1:
                            fight_group.add(Particle(self.rect.center, (4, 4), self.part_colour, 4, self.speed // 0.75))
                        else:
                            fight_group.add(Particle(self.rect.center, (4, 4), self.part_colour, 3, self.speed // 0.75))
                if boss.rect.x < self.rect.x:
                    self.vx -= self.speed / 3 * self.speed_mult
                    self.direction += "W"
                    if self.particles:
                        if randint(1, 2) == 1:
                            fight_group.add(Particle(self.rect.center, (4, 4), self.part_colour, 2, self.speed // 0.75))
                        else:
                            fight_group.add(Particle(self.rect.center, (4, 4), self.part_colour, 1, self.speed // 0.75))
            
            elif isinstance(self.target_type, (tuple, list)):
                try:
                    if self.target_type[1] < self.rect.y:
                        self.vy -= self.speed / 3 * self.speed_mult
                        self.direction = "N"
                        if self.particles:
                            if randint(1, 2) == 1:
                                fight_group.add(Particle(self.rect.center, (4, 4), self.part_colour, 3, self.speed // 0.75))
                            else:
                                fight_group.add(Particle(self.rect.center, (4, 4), self.part_colour, 2, self.speed // 0.75))
                    if self.target_type[1] > self.rect.y:
                        self.vy += self.speed / 3 * self.speed_mult
                        self.direction = "S"
                        if self.particles:
                            if randint(1, 2) == 1:
                                fight_group.add(Particle(self.rect.center, (4, 4), self.part_colour, 1, self.speed // 0.75))
                            else:
                                fight_group.add(Particle(self.rect.center, (4, 4), self.part_colour, 4, self.speed // 0.75))
                    if self.target_type[0] > self.rect.x:
                        self.vx += self.speed / 3 * self.speed_mult
                        self.direction += "E"
                        if self.particles:
                            if randint(1, 2) == 1:
                                fight_group.add(Particle(self.rect.center, (4, 4), self.part_colour, 4, self.speed // 0.75))
                            else:
                                fight_group.add(Particle(self.rect.center, (4, 4), self.part_colour, 3, self.speed // 0.75))
                    if self.target_type[0] < self.rect.x:
                        self.vx -= self.speed / 3 * self.speed_mult
                        self.direction += "W"
                        if self.particles:
                            if randint(1, 2) == 1:
                                fight_group.add(Particle(self.rect.center, (4, 4), self.part_colour, 2, self.speed // 0.75))
                            else:
                                fight_group.add(Particle(self.rect.center, (4, 4), self.part_colour, 1, self.speed // 0.75))
                except TypeError:
                    if player.rect.y < self.rect.y:
                        self.vy -= self.speed / 3 * self.speed_mult
                        self.direction = "N"
                        if self.particles:
                            if randint(1, 2) == 1:
                                fight_group.add(Particle(self.rect.center, (4, 4), self.part_colour, 3, self.speed // 0.75))
                            else:
                                fight_group.add(Particle(self.rect.center, (4, 4), self.part_colour, 2, self.speed // 0.75))
                    if player.rect.y > self.rect.y:
                        self.vy += self.speed / 3 * self.speed_mult
                        self.direction = "S"
                        if self.particles:
                            if randint(1, 2) == 1:
                                fight_group.add(Particle(self.rect.center, (4, 4), self.part_colour, 1, self.speed // 0.75))
                            else:
                                fight_group.add(Particle(self.rect.center, (4, 4), self.part_colour, 4, self.speed // 0.75))
                    if player.rect.x > self.rect.x:
                        self.vx += self.speed / 3 * self.speed_mult
                        self.direction += "E"
                        if self.particles:
                            if randint(1, 2) == 1:
                                fight_group.add(Particle(self.rect.center, (4, 4), self.part_colour, 4, self.speed // 0.75))
                            else:
                                fight_group.add(Particle(self.rect.center, (4, 4), self.part_colour, 3, self.speed // 0.75))
                    if player.rect.x < self.rect.x:
                        self.vx -= self.speed / 3 * self.speed_mult
                        self.direction += "W"
                        if self.particles:
                            if randint(1, 2) == 1:
                                fight_group.add(Particle(self.rect.center, (4, 4), self.part_colour, 2, self.speed // 0.75))
                            else:
                                fight_group.add(Particle(self.rect.center, (4, 4), self.part_colour, 1, self.speed // 0.75))
            
            if self.vx > self.terminal_velocity:
                self.vx = self.terminal_velocity
            if self.vx < -self.terminal_velocity:
                self.vx = -self.terminal_velocity
            if self.vy > self.terminal_velocity:
                self.vy = self.terminal_velocity
            if self.vy < -self.terminal_velocity:
                self.vy = -self.terminal_velocity

            self.rect.x += self.vx
            self.rect.y += self.vy

            if self.direction in ["N", "S"]:
                self.image = self.og_image
            elif self.direction in ["W", "E"]:
                self.image = pygame.transform.rotate(self.og_image, 90)
            elif self.direction in ["NE", "SW"]:
                self.image = pygame.transform.rotate(self.og_image, 45)
            elif self.direction in ["NW", "SE"]:
                self.image = pygame.transform.rotate(self.og_image, 135)
            self.image.fill(self.colour)
            self.image.set_alpha(self.alpha)
            self.rect = self.image.get_rect(center=self.rect.center)

            if isinstance(self.target_type, (tuple, list)):
                try:
                    if self.rect.colliderect(pygame.Rect(self.target_type[0]-8, self.target_type[1]-8, 16, 16)):
                        self.kill()
                except TypeError:
                    pass
        
            for sprite in fight_group:
                if isinstance(sprite, Projectile) and sprite.destructive and not self.destructive and self.rect.colliderect(sprite.rect):
                    self.kill()
                    break
                if not isinstance(sprite, self.dont_hit):
                    try:
                        if isinstance(sprite, self.target_type) and self.rect.colliderect(sprite.rect):
                            if isinstance(sprite, Enemy):
                                sprite.take_damage(self.damage)
                                player.health += self.drain
                                try:
                                    if self.mark: sprite.marked_until = self.mark + pygame.time.get_ticks()
                                except AttributeError:
                                    pass
                            else:
                                sprite.health -= self.damage
                                boss.health += self.drain
                            self.kill()
                            break
                    except TypeError:
                        if self.rect.colliderect(sprite.rect) and not isinstance(sprite, (Projectile, HomingProjectile, Particle, ParticleEmitter)):
                            if isinstance(sprite, Enemy):
                                sprite.take_damage(self.damage)
                                player.health += self.drain
                                if self.mark:
                                    sprite.marked_until = self.mark + pygame.time.get_ticks()
                            elif isinstance(sprite, Player):
                                sprite.take_damage(self.damage, evasion_mod=-self.resist_evasion)
                                boss.health += self.drain
                            else:
                                sprite.health -= self.damage
                            self.kill()
                            break
        
            if self.seeking:
                if self.attack_time < pygame.time.get_ticks() and not self.attacked:
                    self.image = pygame.transform.scale(self.image, (8, 8))
                    self.image.fill(D_RED)
                    self.rect = self.image.get_rect(center=self.target)
                    self.attacked = True
                    self.part_colour = ORANGE
                if self.attack_time < pygame.time.get_ticks():
                    self.image = pygame.transform.scale(self.image, (self.rect.width + 2, self.rect.height + 2))
                    self.rect = self.image.get_rect(center=self.target)
                    fight_group.add(Particle(self.rect.center, (4, 4), self.part_colour, 1, self.speed // 0.75))
                    fight_group.add(Particle(self.rect.center, (4, 4), self.part_colour, 2, self.speed // 0.75))
                    fight_group.add(Particle(self.rect.center, (4, 4), self.part_colour, 3, self.speed // 0.75))
                    fight_group.add(Particle(self.rect.center, (4, 4), self.part_colour, 4, self.speed // 0.75))
                if self.attack_time + 500 < pygame.time.get_ticks():
                    self.kill()
        
            if not self.rect.colliderect(gamescreen_rect) and not self.seeking:
                global score
                if self.target_type == Enemy:
                    score -= self.damage
                if self.target_type == Player:
                    score += self.damage
                if self.split:
                    random_dir = randint(1, 3)
                    if random_dir == 1:
                        fight_group.add(HomingProjectile(self.rect.center, self.size, self.damage, self.speed, self.direction, self.colour, target_type=self.target_type, particles=[self.particles, self.part_colour], drain=self.drain, destructive=self.destructive, resist_evasion=self.resist_evasion))
                        fight_group.add(HomingProjectile(self.rect.center, self.size, self.damage, self.speed, self.direction, self.colour, target_type=self.target_type, particles=[self.particles, self.part_colour], drain=self.drain, destructive=self.destructive, resist_evasion=self.resist_evasion))
                    elif random_dir == 2:
                        fight_group.add(HomingProjectile(self.rect.center, self.size, self.damage, self.speed, self.direction, self.colour, target_type=self.target_type, particles=[self.particles, self.part_colour], drain=self.drain, destructive=self.destructive, resist_evasion=self.resist_evasion))
                        fight_group.add(HomingProjectile(self.rect.center, self.size, self.damage, self.speed, self.direction, self.colour, target_type=self.target_type, particles=[self.particles, self.part_colour], drain=self.drain, destructive=self.destructive, resist_evasion=self.resist_evasion))
                    elif random_dir == 3:
                        fight_group.add(HomingProjectile(self.rect.center, self.size, self.damage, self.speed, self.direction, self.colour, target_type=self.target_type, particles=[self.particles, self.part_colour], drain=self.drain, destructive=self.destructive, resist_evasion=self.resist_evasion))
                        fight_group.add(HomingProjectile(self.rect.center, self.size, self.damage, self.speed, self.direction, self.colour, target_type=self.target_type, particles=[self.particles, self.part_colour], drain=self.drain, destructive=self.destructive, resist_evasion=self.resist_evasion))
                self.kill()
            
            if self.entry_time + self.termination_time < pygame.time.get_ticks():
                self.kill()
        
        if self.delay > 0:
            self.delay -= 1
        
    def abort(self):
        self.kill()

class BouncingProjectile(pygame.sprite.Sprite):
    def __init__(self, pos, size, damage, speed, direction, colour, target_type=Enemy, particles=[True, WHITE], bounces=1, seeking=False, delay=0, drain=0, destructive=False, evasion_resist=0, split=False): # Particles list is 'particles enabled' then 'particle colour'
        super().__init__()
        self.image = pygame.Surface(size, pygame.SRCALPHA)
        pygame.draw.circle(self.image, colour, (size[0] // 2, size[1] // 2), size[0] // 2)
        self.rect = self.image.get_rect(center=pos)
        self.size = size
        self.damage = damage
        self.speed = speed
        self.direction = direction
        self.target_type = target_type
        self.particles = particles[0]
        self.part_colour = particles[1]
        self.seeking = seeking
        self.delay = delay
        self.drain = drain
        self.destructive = destructive
        self.bounces = bounces
        self.evasion_resist = evasion_resist
        self.colour = colour
        self.split = split
        if seeking:
            if self.target_type == Player:
                self.target = player.rect.center
            elif self.target_type == Enemy:
                self.target = boss.rect.center
            self.attack_time = pygame.time.get_ticks() + 2000
            self.attacked = False
            fight_group.add(ParticleEmitter(self.target, (4, 4), L_RED, 4, 1000, 3))
        
    def update(self):
        if self.delay <= 0:
            if self.direction == "N":
                self.rect.y -= self.speed
                if self.particles:
                    if randint(1, 2) == 1:
                        fight_group.add(Particle(self.rect.center, (4, 4), self.part_colour, 3, self.speed // 0.75))
                    else:
                        fight_group.add(Particle(self.rect.center, (4, 4), self.part_colour, 2, self.speed // 0.75))
            if self.direction == "E":
                self.rect.x += self.speed
                if self.particles:
                    if randint(1, 2) == 1:
                        fight_group.add(Particle(self.rect.center, (4, 4), self.part_colour, 4, self.speed // 0.75))
                    else:
                        fight_group.add(Particle(self.rect.center, (4, 4), self.part_colour, 3, self.speed // 0.75))
            if self.direction == "S":
                self.rect.y += self.speed
                if self.particles:
                    if randint(1, 2) == 1:
                        fight_group.add(Particle(self.rect.center, (4, 4), self.part_colour, 1, self.speed // 0.75))
                    else:
                        fight_group.add(Particle(self.rect.center, (4, 4), self.part_colour, 4, self.speed // 0.75))
            if self.direction == "W":
                self.rect.x -= self.speed
                if self.particles:
                    if randint(1, 2) == 1:
                        fight_group.add(Particle(self.rect.center, (4, 4), self.part_colour, 2, self.speed // 0.75))
                    else:
                        fight_group.add(Particle(self.rect.center, (4, 4), self.part_colour, 1, self.speed // 0.75))
            if self.direction == "NE":
                self.rect.x += self.speed // 2
                self.rect.y -= self.speed // 2
                if self.particles:
                    fight_group.add(Particle(self.rect.center, (4, 4), self.part_colour, 3, self.speed//0.75))
            if self.direction == "SE":
                self.rect.x += self.speed // 2
                self.rect.y += self.speed // 2
                if self.particles:
                    fight_group.add(Particle(self.rect.center, (4, 4), self.part_colour, 4, self.speed//0.75))
            if self.direction == "SW":
                self.rect.x -= self.speed // 2
                self.rect.y += self.speed // 2
                if self.particles:
                    fight_group.add(Particle(self.rect.center, (4, 4), self.part_colour, 1, self.speed//0.75))
            if self.direction == "NW":
                self.rect.x -= self.speed // 2
                self.rect.y -= self.speed // 2
                if self.particles:
                    fight_group.add(Particle(self.rect.center, (4, 4), self.part_colour, 2, self.speed//0.75))

            for sprite in fight_group:
                if isinstance(sprite, Projectile) and sprite.destructive and not self.destructive and self.rect.colliderect(sprite.rect):
                    self.kill()
                    break
                if isinstance(sprite, self.target_type) and self.rect.colliderect(sprite.rect):
                    if isinstance(sprite, Enemy):
                        sprite.take_damage(self.damage)
                        player.health += self.drain
                    else:
                        sprite.take_damage(self.damage, evasion_mod=-self.evasion_resist)
                        boss.health += self.drain
                    self.kill()
                    break
        
            if self.seeking:
                if self.attack_time < pygame.time.get_ticks() and not self.attacked:
                    self.destructive = True
                    self.image = pygame.transform.scale(self.image, (8, 8))
                    self.image.fill(D_RED)
                    self.rect = self.image.get_rect(center=self.target)
                    self.attacked = True
                    self.part_colour = ORANGE
                if self.attack_time < pygame.time.get_ticks():
                    self.image = pygame.transform.scale(self.image, (self.rect.width + 2, self.rect.height + 2))
                    self.rect = self.image.get_rect(center=self.target)
                    fight_group.add(Particle(self.rect.center, (4, 4), self.part_colour, 1, self.speed // 0.75))
                    fight_group.add(Particle(self.rect.center, (4, 4), self.part_colour, 2, self.speed // 0.75))
                    fight_group.add(Particle(self.rect.center, (4, 4), self.part_colour, 3, self.speed // 0.75))
                    fight_group.add(Particle(self.rect.center, (4, 4), self.part_colour, 4, self.speed // 0.75))
                if self.attack_time + 500 < pygame.time.get_ticks():
                    self.kill()
        
            if not self.rect.colliderect(gamescreen_rect) and not self.seeking:
                random_dir = randint(1, 3)
                if random_dir == 1: 
                    if self.split:
                        fight_group.add(Projectile(self.rect.center, self.size, self.damage, self.speed, adjacent_direction(inverse_direction(self.direction))[0], self.colour, target_type=self.target_type, particles=[self.particles, self.part_colour], drain=self.drain, destructive=self.destructive, evasion_resist=self.evasion_resist))
                        fight_group.add(Projectile(self.rect.center, self.size, self.damage, self.speed, adjacent_direction(inverse_direction(self.direction))[1], self.colour, target_type=self.target_type, particles=[self.particles, self.part_colour], drain=self.drain, destructive=self.destructive, evasion_resist=self.evasion_resist))
                    self.direction = inverse_direction(self.direction)
                elif random_dir == 2:
                    if self.split:
                        fight_group.add(Projectile(self.rect.center, self.size, self.damage, self.speed, inverse_direction(self.direction), self.colour, target_type=self.target_type, particles=[self.particles, self.part_colour], drain=self.drain, destructive=self.destructive, evasion_resist=self.evasion_resist))
                        fight_group.add(Projectile(self.rect.center, self.size, self.damage, self.speed, adjacent_direction(inverse_direction(self.direction))[1], self.colour, target_type=self.target_type, particles=[self.particles, self.part_colour], drain=self.drain, destructive=self.destructive, evasion_resist=self.evasion_resist))
                    self.direction = adjacent_direction(inverse_direction(self.direction))[0]
                elif random_dir == 3:
                    if self.split:
                        fight_group.add(Projectile(self.rect.center, self.size, self.damage, self.speed, adjacent_direction(inverse_direction(self.direction))[0], self.colour, target_type=self.target_type, particles=[self.particles, self.part_colour], drain=self.drain, destructive=self.destructive, evasion_resist=self.evasion_resist))
                        fight_group.add(Projectile(self.rect.center, self.size, self.damage, self.speed, inverse_direction(self.direction), self.colour, target_type=self.target_type, particles=[self.particles, self.part_colour], drain=self.drain, destructive=self.destructive, evasion_resist=self.evasion_resist))
                    self.direction = adjacent_direction(inverse_direction(self.direction))[1]
                self.bounces -= 1
                if self.bounces < 0:
                    global score
                    if self.target_type == Enemy:
                        score -= self.damage
                    if self.target_type == Player:
                        score += self.damage
                    self.kill()
                if self.rect.x <= gamescreen_rect.left: self.rect.x = gamescreen_rect.left + 16
                if self.rect.x >= gamescreen_rect.right - self.rect.width: self.rect.x = gamescreen_rect.right - 16
                if self.rect.y <= gamescreen_rect.top: self.rect.y = gamescreen_rect.top + 16
                if self.rect.y >= gamescreen_rect.bottom - self.rect.height: self.rect.y = gamescreen_rect.bottom - 16

        if self.delay > 0:
            self.delay -= 1
        
    def abort(self):
        self.kill()

class Turret(pygame.sprite.Sprite):
    def __init__(self, pos, colour, size, fire_rate, duration, psize, pdamage, pspeed, pdir, pcolour, ptype=0, ptarget=Player, ppart=[True, WHITE], pseek=False, pdelay=0, pdrain=0, pdest=False, pres=0, pbounce=0):
        super().__init__()
        self.image = pygame.Surface(size)
        self.image.fill(colour)
        self.rect = self.image.get_rect(center=pos)
        
        self.shot_cool = fire_rate
        self.shot_time = 0
        self.last_until = pygame.time.get_ticks() + duration

        self.direction = pdir  # This is either directional (e.g. "N", "W", "SE") or following ("c", "i", "ci"). c is cardinal (NSEW), i is intercardinal (NE, SE, SW, NW), ci is all 8 
        self.facing = "N"
        self.proj = [psize, pdamage, pspeed, pcolour, ptarget, ppart, pseek, pdelay, pdrain, pdest, pres, pbounce]
        self.proj_type = ptype # 0 is Normal, 1 is Homing, 2 is Bouncy
    
    def update(self):
        proj = self.proj
        if self.direction == "c":
            if abs(player.rect.x - self.rect.x) > abs(player.rect.y - self.rect.y):
                if player.rect.x > self.rect.x:
                    self.facing = "E"
                else:
                    self.facing = "W"
            else:
                if player.rect.y > self.rect.y:
                    self.facing = "S"
                else:
                    self.facing = "N"

        elif self.direction == "i":
            if player.rect.y > self.rect.y:
                self.facing = "S"
            else:
                self.facing = "N"
            if player.rect.x > self.rect.x:
                self.facing += "E"
            else:
                self.facing += "W"
        
        elif self.direction == "ci":
            if abs(player.rect.y - self.rect.y) > 64:
                if player.rect.y > self.rect.y:
                    self.facing = "S"
                else:
                    self.facing = "N"
            if abs(player.rect.x - self.rect.x) > 64:
                if player.rect.x > self.rect.x:
                    self.facing += "E"
                else:
                    self.facing += "W"
        
        if self.shot_cool + self.shot_time < pygame.time.get_ticks():
            if self.direction in "ci":
                if self.proj_type == 0:
                    fight_group.add(Projectile(self.rect.center, proj[0], proj[1], proj[2], self.facing, proj[3], target_type=proj[4], particles=proj[5], seeking=proj[6], delay=proj[7], drain=proj[8], destructive=proj[9], evasion_resist=proj[10]))
                if self.proj_type == 1:
                    fight_group.add(HomingProjectile(self.rect.center, proj[0], proj[1], proj[2], self.facing, proj[3], target_type=proj[4], particles=proj[5], seeking=proj[6], delay=proj[7], drain=proj[8], destructive=proj[9], resist_evasion=proj[10]))
                if self.proj_type == 2:
                    fight_group.add(BouncingProjectile(self.rect.center, proj[0], proj[1], proj[2], self.facing, proj[3], target_type=proj[4], particles=proj[5], bounces=proj[11], seeking=proj[6], delay=proj[7], drain=proj[8], destructive=proj[9], evasion_resist=proj[10]))
            else:
                if self.proj_type == 0:
                    fight_group.add(Projectile(self.rect.center, proj[0], proj[1], proj[2], self.direction, proj[3], target_type=proj[4], particles=proj[5], seeking=proj[6], delay=proj[7], drain=proj[8], destructive=proj[9], evasion_resist=proj[10]))
                if self.proj_type == 1:
                    fight_group.add(HomingProjectile(self.rect.center, proj[0], proj[1], proj[2], self.direction, proj[3], target_type=proj[4], particles=proj[5], seeking=proj[6], delay=proj[7], drain=proj[8], destructive=proj[9], resist_evasion=proj[10]))
                if self.proj_type == 2:
                    fight_group.add(BouncingProjectile(self.rect.center, proj[0], proj[1], proj[2], self.direction, proj[3], target_type=proj[4], particles=proj[5], bounces=proj[11], seeking=proj[6], delay=proj[7], drain=proj[8], destructive=proj[9], evasion_resist=proj[10]))

            self.shot_time = pygame.time.get_ticks()
            
        if self.last_until < pygame.time.get_ticks():
            self.kill()
    
    def abort(self):
        self.kill()

# Visual Classes
class Particle(pygame.sprite.Sprite):
    def __init__(self, pos, size, colour, quadrant, speed, strict_move=False):
        super().__init__()
        self.image = pygame.Surface(size, pygame.SRCALPHA)
        pygame.draw.circle(self.image, colour, (size[0] // 2, size[1] // 2), size[0] // 2)
        self.rect = self.image.get_rect(center=pos)
        self.quadrant = quadrant
        self.speed = speed
        self.strict_move = strict_move
    
    def update(self):
        if self.quadrant == 1:
            if self.strict_move:
                self.rect.x += self.speed
            else:
                if randint(1, 2) == 1:
                    self.rect.x += self.speed
                else:
                    self.rect.y -= self.speed
        if self.quadrant == 2:
            if self.strict_move:
                self.rect.y += self.speed
            else:
                if randint(1, 2) == 1:
                    self.rect.y += self.speed
                else:
                    self.rect.x += self.speed
        if self.quadrant == 3:
            if self.strict_move:
                self.rect.x -= self.speed
            else:
                if randint(1, 2) == 1:
                    self.rect.x -= self.speed
                else:
                    self.rect.y += self.speed
        if self.quadrant == 4:
            if self.strict_move:
                self.rect.y -= self.speed
            else:
                if randint(1, 2) == 1:
                    self.rect.y -= self.speed
                else:
                    self.rect.x -= self.speed
        
        if not self.rect.colliderect(gamescreen_rect):
            self.kill()
        
        if random() < 0.1:
            self.kill()
    
    def abort(self):
        self.kill()

class ParticleEmitter(pygame.sprite.Sprite):
    def __init__(self, pos, size, colour, speed, duration, emissionRate=1):
        super().__init__()
        self.image = pygame.Surface((4, 4), pygame.SRCALPHA)
        self.rect = self.image.get_rect(center=pos)
        
        self.size = size
        self.colour = colour
        self.speed = speed
        self.duration = pygame.time.get_ticks() + duration
        self.emission_rate = emissionRate
        
    def update(self):
        if isinstance(self.emission_rate, int): 
            for rate in range(self.emission_rate):
                fight_group.add(Particle(self.rect.center, self.size, self.colour, 1, self.speed))
                fight_group.add(Particle(self.rect.center, self.size, self.colour, 2, self.speed))
                fight_group.add(Particle(self.rect.center, self.size, self.colour, 3, self.speed))
                fight_group.add(Particle(self.rect.center, self.size, self.colour, 4, self.speed))
        elif random() < self.emission_rate:
            fight_group.add(Particle(self.rect.center, self.size, self.colour, 1, self.speed))
            fight_group.add(Particle(self.rect.center, self.size, self.colour, 2, self.speed))
            fight_group.add(Particle(self.rect.center, self.size, self.colour, 3, self.speed))
            fight_group.add(Particle(self.rect.center, self.size, self.colour, 4, self.speed))        
        
        if self.duration < pygame.time.get_ticks():
            self.kill()
    
    def abort(self):
        self.kill()

class Fadebox(pygame.sprite.Sprite):
    def __init__(self, colour, speed=1):
        super().__init__()
        self.image = pygame.Surface((560, 432))
        self.image.fill(colour)
        self.rect = self.image.get_rect(topleft=(0, 48))

        self.speed = speed
        self.alpha = 255
    
    def update(self):
        self.alpha -= self.speed
        self.image.set_alpha(self.alpha)
        if self.alpha <= 0:
            self.kill()

    def abort(self):
        self.kill()

# UI Classes
class IconButton(pygame.sprite.Sprite):
    def __init__(self, pos, image, size, spin=[0, 0], effect=None, reset=True):
        super().__init__()
        self.image = pygame.image.load(image).convert_alpha()
        self.og_image = self.image = pygame.transform.scale(self.image, size)
        self.rect = self.image.get_rect(center=pos)
        self.spin = spin[0]
        self.spin_speed = spin[1]
        self.effect = effect
        self.angle = 0
        self.spin_time = spin[0] * 5
        self.pressed = False
        self.reset = reset
    
    def update(self):
        mouse_pos = pygame.mouse.get_pos()
        if self.rect.collidepoint(mouse_pos) and pygame.mouse.get_pressed()[0]:
            self.pressed = True
        
        if self.pressed and self.spin_time > 0:
            if self.angle < 360:
                self.angle += self.spin_speed
                self.image = pygame.transform.rotate(self.og_image, -self.angle)
                self.rect = self.image.get_rect(center=self.rect.center)
            else:
                self.angle = 0
                self.image = pygame.transform.scale(self.og_image, (self.rect.width, self.rect.height))
                self.rect = self.image.get_rect(center=self.rect.center)
            self.spin_time -= 1
        elif self.pressed and self.spin_time <= 0:
            self.pressed = False
            self.spin_time = self.spin * 5
            if self.reset:
                self.angle = 0
                self.image = pygame.transform.scale(self.og_image, (self.rect.width, self.rect.height))
                self.rect = self.image.get_rect(center=self.rect.center)
            if self.effect:
                self.effect()

class TextButton(pygame.sprite.Sprite):
    def __init__(self, pos, text, font, txt_colour, bg_colour, hover_colour=None, effect=None):
        super().__init__()
        self.text = text
        self.font = font
        self.colour = txt_colour
        self.bg_colour = bg_colour
        self.hover_colour = hover_colour
        self.t_image = self.font.render(self.text, True, self.colour)
        self.t_rect = self.t_image.get_rect(topleft=pos)
        self.image = pygame.Surface((self.t_rect.width + 8, self.t_rect.height + 8))
        self.image.fill(self.bg_colour)
        self.rect = self.image.get_rect(topleft=(pos[0] - 4, pos[1] - 4))
        self.image.blit(self.t_image, (4, 4))
        self.effect = effect
        self.press_cool = 0
    
    def update(self):
        mouse_pos = pygame.mouse.get_pos()
        if self.rect.collidepoint(mouse_pos) and self.hover_colour:
            self.image.fill(self.hover_colour)
            self.image.blit(self.t_image, (4, 4))
        else:
            self.image.fill(self.bg_colour)
            self.image.blit(self.t_image, (4, 4))

        self.press_cool -= 1

        if self.rect.collidepoint(mouse_pos) and pygame.mouse.get_pressed()[0]:
            if self.effect and self.press_cool <= 0:
                self.effect()
                self.press_cool = 15

# Modding
class Mod:
    def __init__(self, name, password):
        self.name = name
        self.file_name = name.lower().translate(str.maketrans({c: "-" for c in "><\"|?*#%&$!'+~"}| {c: "_" for c in ":/\\}{@= "}))
        self.creation_data = ["Me", 0.5, "v1.0", "This is a Mod", password]
        self.structure = {
            f"{name}": {
                "bosses": {},
                "assets": {},
                "data.json": {}
            }
        }

# Groups
player = Player((16, 464))
boss_list = [
    Mage((280, 240)), Bomber((280, 240)), Warper((280, 240)), Cleric((280, 240)), Defender((280, 264)), 
    Twister((280, 240)), Summoner((280, 240)), Artificer((280, 240)), Sorcerer((280, 240)), Vampire((280, 240)), 
    Ranger((280, 240)), Shadow((280, 240)), Magnet((280, 240)), Decayed((280, 240)), Zombie((280, 240)),
    Illusionist((280, 240)), Jester((280, 240)), Ship((520, 240)), Rogue((280, 240)), GameMaster((280, 100)),
    Rubble((280, 240)), Singe((280, 240)), Tide((280, 240)), Tempest((280, 240)), Titan((280, 320))
    ]

def reset_bosses():
    global boss_list
    boss_list = [
    Mage((280, 240)), Bomber((280, 240)), Warper((280, 240)), Cleric((280, 240)), Defender((280, 264)), 
    Twister((280, 240)), Summoner((280, 240)), Artificer((280, 240)), Sorcerer((280, 240)), Vampire((280, 240)), 
    Ranger((280, 240)), Shadow((280, 240)), Magnet((280, 240)), Decayed((280, 240)), Zombie((280, 240)),
    Illusionist((280, 240)), Jester((280, 240)), Ship((520, 240)), Rogue((280, 240)), GameMaster((280, 100)),
    Rubble((280, 240)), Singe((280, 240)), Tide((280, 240)), Tempest((280, 240)), Titan((280, 320))
    ]

def settings():
    global game_state, setting_state
    game_state = "Settings"
    setting_state = "Main"

def mods_maker():
    global game_state, active_mod
    mod_name = simpledialog.askstring("Name your Mod", "What is the Name of your Mod?")
    try:
        encrypted_password = int(simpledialog.askstring("Password", "Create a 5 Digit Password for this Mod. \n Please Remember this Password when editting in future. \n An Invalid Password will be replaced with 12345."))
        while len(str(encrypted_password)) < 5:
            encrypted_password *= 10
    except (TypeError, ValueError):
        encrypted_password = 12345
    
    rem_enc_pass = list(str(encrypted_password))
    encryption_num = randint(5, 48)
    password_block = str(encryption_num)
    if len(password_block) == 1:
        password_block = "0" + password_block
    for i in range(62):
        if i+3 in list(range(encryption_num, encryption_num + 4)):
            password_block += rem_enc_pass.pop(0)
        else:
            password_block += str(randint(0, 9))

    active_mod = Mod(mod_name, password_block)
    Path(f"Mods/{active_mod.file_name}/Bosses").mkdir(parents=True, exist_ok=True)
    Path(f"Mods/{active_mod.file_name}/Textures").mkdir(exist_ok=True)
    mod_img_src = Path("Assets/Images/mods_default.png")
    copy2(mod_img_src, Path(f"Mods/{active_mod.file_name}/Textures") / "mod_icon.png")
    with open(f"Mods/{active_mod.file_name}/data.json", "w") as f:
        json.dump({
            "name": mod_name,
            "profile": "Textures/mod_icon.png",
            "description": "This is a Mod,",
            "password": password_block
        }, f, indent=4)
    with open("Mods/config.json", "r") as f:
        config_data = json.load(f)
    config_data["mods"][active_mod.file_name] = ["Me", game_version, "v1.0", True]
    with open("Mods/config.json", "w") as f:
        json.dump(config_data, f, indent=4)
    game_state = "Mod Maker"

def substate(state):
    global setting_state
    setting_state = state

def modstate(state):
    global mod_maker_state
    mod_maker_state = state

def mod_home_edit(var):
    try:
        if var == "Version":
            active_mod.creation_data[2] = "v" + simpledialog.askstring(f"Mod Version ({active_mod.creation_data[2]})", "What Version is your Mod On?")
        elif var == "GV":
            active_mod.creation_data[1] = simpledialog.askfloat(f"Intended Game Version ({active_mod.creation_data[1]})", "What Game Version is your Mod For?")
        elif var == "Author":
            active_mod.creation_data[0] = simpledialog.askstring(f"Mod Author ({active_mod.creation_data[0]})", "Who developed this Mod?")
        elif var == "Desc":
            active_mod.creation_data[3] = simpledialog.askstring(f"Mod Description", "Please Provide a Description for this Mod.")
    except TypeError:
        pass

def activate_binding(key):
    global binding, bind_key
    binding = True
    bind_key = key

def select_class(clss):
    global class_select_group, save_data, game_state
    player.change_class(clss)
    class_select_group.empty()
    save_data["class"] = clss
    save_data["class_selected"] = True
    game_state = "Fight"
    game_state = "Fight"
    pygame.mixer.music.load("Assets/Audio/boss.mp3")
    pygame.mixer.music.play(-1)
    player.health = player.max_health

boss = None
fight_group = pygame.sprite.LayeredUpdates()
fight_group.add(player, layer=3)
selected = False

menu_group = pygame.sprite.Group()
settings_button = IconButton((528, 448), "Assets/Images/settings_icon.png", (64, 64), spin=[6, 9], effect=lambda: settings())
menu_group.add(settings_button)

mod_maker_group = pygame.sprite.Group()
for line, name in enumerate(mod_maker_states):
    mod_maker_group.add(IconButton((52, 52 + line * 128), f"Assets/Images/mod_{name.lower()}.png", (96, 96), effect=lambda name=name: modstate(name)))

home_mod_group = pygame.sprite.Group()
version_edit = IconButton((520, 108), "Assets/Images/edit_pencil.png", (64, 64), effect=lambda: mod_home_edit("Version"))
gv_edit = IconButton((520, 188), "Assets/Images/edit_pencil.png", (64, 64), effect=lambda: mod_home_edit("GV"))
author_edit = IconButton((520, 268), "Assets/Images/edit_pencil.png", (64, 64), effect=lambda: mod_home_edit("Author"))
desc_edit = IconButton((520, 348), "Assets/Images/edit_pencil.png", (64, 64), effect=lambda: mod_home_edit("Desc"))
home_mod_group.add(version_edit, gv_edit, author_edit, desc_edit)

settings_group = pygame.sprite.Group()
for line, name in enumerate(setting_states):
    settings_group.add(TextButton((4, 122 + line * 28), name, note_font, WHITE, UI, hover_colour=D_UI, effect=lambda name=name: substate(name)))

main_settings_group = pygame.sprite.Group()
shot_vol_up = TextButton((310, 140), "+", note_font, WHITE, L_UI, hover_colour=UI, effect=lambda: shot_sound.set_volume(min(1, shot_sound.get_volume() + 0.1)))
shot_vol_down = TextButton((130, 140), "--", note_font, WHITE, L_UI, hover_colour=UI, effect=lambda: shot_sound.set_volume(max(0, shot_sound.get_volume() - 0.1)))
super_vol_up = TextButton((315, 164), "+", note_font, WHITE, L_UI, hover_colour=UI, effect=lambda: blast_sound.set_volume(min(1, blast_sound.get_volume() + 0.1)))
super_vol_down = TextButton((130, 164), "--", note_font, WHITE, L_UI, hover_colour=UI, effect=lambda: blast_sound.set_volume(max(0, blast_sound.get_volume() - 0.1)))
ult_vol_up = TextButton((340, 188), "+", note_font, WHITE, L_UI, hover_colour=UI, effect=lambda: heal_sound.set_volume(min(1, heal_sound.get_volume() + 0.1)))
ult_vol_down = TextButton((130, 188), "--", note_font, WHITE, L_UI, hover_colour=UI, effect=lambda: heal_sound.set_volume(max(0, heal_sound.get_volume() - 0.1)))
hurt_vol_up = TextButton((310, 212), "+", note_font, WHITE, L_UI, hover_colour=UI, effect=lambda: hurt_sound.set_volume(min(1, hurt_sound.get_volume() + 0.1)))
hurt_vol_down = TextButton((130, 212), "--", note_font, WHITE, L_UI, hover_colour=UI, effect=lambda: hurt_sound.set_volume(max(0, hurt_sound.get_volume() - 0.1)))
dodge_vol_up = TextButton((320, 236), "+", note_font, WHITE, L_UI, hover_colour=UI, effect=lambda: dodge_sound.set_volume(min(1, dodge_sound.get_volume() + 0.1)))
dodge_vol_down = TextButton((130, 236), "--", note_font, WHITE, L_UI, hover_colour=UI, effect=lambda: dodge_sound.set_volume(max(0, dodge_sound.get_volume() - 0.1)))
bgm_vol_up = TextButton((305, 260), "+", note_font, WHITE, L_UI, hover_colour=UI, effect=lambda: pygame.mixer.music.set_volume(min(1, pygame.mixer.music.get_volume() + 0.1)))
bgm_vol_down = TextButton((130, 260), "--", note_font, WHITE, L_UI, hover_colour=UI, effect=lambda: pygame.mixer.music.set_volume(max(0, pygame.mixer.music.get_volume() - 0.1)))
main_settings_group.add(shot_vol_up, shot_vol_down, super_vol_up, super_vol_down, ult_vol_up, ult_vol_down, hurt_vol_up, hurt_vol_down, dodge_vol_up, dodge_vol_down, bgm_vol_up, bgm_vol_down)

controls_group = pygame.sprite.Group()
for key, value in keybinds.items():
    controls_group.add(TextButton((120, 142 + list(keybinds.keys()).index(key) * 28), f"{key}: {value}", note_font, WHITE, L_UI, hover_colour=UI, effect=lambda k=key: activate_binding(k)))

mod_settings_group = pygame.sprite.Group()
make_new_mod = TextButton((120, 160), "Make A New Mod", note_font, WHITE, L_UI, hover_colour=UI, effect=lambda: mods_maker())
mod_settings_group.add(make_new_mod)

class_select_group = pygame.sprite.Group()

upgrades = [
    {"name": "Health Boost", "cost": "0025", "level": 0, "max_level": 10, "effect": lambda: setattr(player, "max_health", player.max_health + 5)},
    {"name": "Rocketing Shots", "cost": "0020", "level": 0, "max_level": 10, "effect": lambda: setattr(player, "shot_speed", player.shot_speed + 2)},
    {"name": "Stronger Shots", "cost": "0080", "level": 0, "max_level": 3, "effect": lambda: setattr(player, "shot_damage", player.shot_damage + 1)},
    {"name": "Quicker Shots", "cost": "0030", "level": 0, "max_level": 5, "effect": lambda: setattr(player, "shot_cool", player.shot_cool - 100)},
    {"name": "Evasion", "cost": "0035", "level": 0, "max_level": 10, "effect": lambda: setattr(player, "evasion", player.evasion + 0.05)},
    {"name": "Swiftness", "cost": "0025", "level": 0, "max_level": 4, "effect": lambda: setattr(player, "speed", player.speed + 1)},
    {"name": "Recovery", "cost": "0050", "level": 0, "max_level": 5, "effect": lambda: setattr(player, "regen", player.regen + 0.05)},
    {"name": "Vampirism", "cost": "0075", "level": 0, "max_level": 10, "effect": lambda: setattr(player, "drain", player.drain + 0.05)},
    {"name": "Final Stand", "cost": "1000", "level": 0, "max_level": 1, "effect": lambda: setattr(player, "final_stand", True)}
]

for u in save_data["upgrades"]:
    for i in dex(upgrades):
        if upgrades[i]["name"] == u:
            upgrades[i]["level"] = save_data["upgrades"][u]

visible_upgrades = [0, 1, 2, 3, 4]
visible_bosses = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9]

for u in upgrades:
    for l in range(u["level"]):
        u["effect"]()

# Mainloop
reset = False
custom = False
custom_boss_sequence = []
running = True
chosen = False
chos_3 = []

while running:
    if game_state == "Menu":
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    if save_data["class_selected"]:
                        game_state = "Fight"
                        pygame.mixer.music.load("Assets/Audio/boss.mp3")
                        pygame.mixer.music.play(-1)
                        player.health = player.max_health
                    else: game_state = "Class Select"
                if event.key == pygame.K_r and save_data["bonuses_unlocked"]:
                    random_bosses = not random_bosses
                if event.key == pygame.K_m:
                    game_state = "Upgrades"
                if event.key == pygame.K_c and save_data["bonuses_unlocked"]:
                    custom = True
                    game_state = "Custom Mode"
                if event.key == pygame.K_ESCAPE:
                    answer = messagebox.askyesno("Reset Save", "Are you sure you want to reset your save? \n\n This action cannot be undone. \n This action will close the game.")
                    if answer:
                        reset = True
                        running = False

        screen.fill(BG)

        screen.blit(title_font.render("The Dungeon Lurks", True, WHITE), (0, 0))
        screen.blit(subtitle_font.render(f"v{game_version}: {update_name}", True, WHITE), (0, 48))
        screen.blit(subtitle_font.render("Press SPACE to Begin!", True, WHITE), (88, 256))
        screen.blit(note_font.render("Press M to open Upgrades!", True, WHITE), (0, 96))
        if save_data["bonuses_unlocked"]:
            screen.blit(note_font.render(f"Randomised Bosses: {random_bosses} | Press R to Toggle.", True, WHITE), (0, 120))
            screen.blit(note_font.render(f"Press C to play Custom Mode.", True, WHITE), (0, 144))

        menu_group.update()
        menu_group.draw(screen)

        pygame.display.flip()
        clock.tick(FPS)
    
    if game_state == "Fight":
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
        
        if redness < max(0, 128 - int(255/player.max_health * player.health)) // 4: redness = max(0, 128 - int(255/player.max_health * player.health)) // 3
        if redness > max(0, 128 - int(255/player.max_health * player.health)) // 4: redness -= 1
        if redness < 0: redness = 0
        if redness > 255: redness = 255
        
        if boss == None or boss.health <= 0:
            player.health = min(int(player.health + (player.max_health * player.regen)), player.max_health)
            if boss:
                boss.update()
                score += 500
                if player.ability_name == "Looter":
                    receive_money(player.ability_value)
            for x in fight_group:
                x.abort()
            try:
                if custom:
                    if random_bosses: boss = custom_boss_sequence.pop(randint(0, len(custom_boss_sequence) -1))
                    else: boss = custom_boss_sequence.pop(0)
                elif random_bosses: boss = boss_list.pop(randint(0, len(boss_list) -1))
                else: boss = boss_list.pop(0)
                boss.add(fight_group)
                boss.shot_time = pygame.time.get_ticks() + 500
                boss.super_time = pygame.time.get_ticks() + 500
                if hasattr(boss, "spec_time"): boss.spec_time = pygame.time.get_ticks() + 500
                if hasattr(boss, "burst_time"): boss.burst_time = pygame.time.get_ticks() + 500
                if hasattr(boss, "ability_time"): boss.ability_time = pygame.time.get_ticks() + 500
                if hasattr(boss, "tp_time"): boss.tp_time = pygame.time.get_ticks() + 500
                if boss.name == "The Solemn Defender":
                    pygame.mixer.music.load("Assets/Audio/defender.mp3")
                else:
                    pygame.mixer.music.load("Assets/Audio/boss.mp3")
                pygame.mixer.music.play(-1)
            except (IndexError, ValueError):
                player.kill()
            
        screen.fill(BG)

        if boss.test_invuln():
            b_surf = pygame.Surface((boss.rect.w * 2, boss.rect.h * 2), pygame.SRCALPHA)
            pygame.draw.circle(b_surf, (63, 63, 255, 128), b_surf.get_rect().center, boss.rect.w // 1.4 + 4)
            screen.blit(b_surf, (boss.rect.left - (boss.rect.w//2), boss.rect.top - (boss.rect.h//2)))
            pygame.draw.circle(screen, D_BLUE, boss.rect.center, boss.rect.w // 1.4 + 6, 4)
        
        fight_group.update()
        fight_group.draw(screen)
                

        ui_rect = pygame.Surface((screen.get_width(), 48))
        ui_rect.fill(UI)
        screen.blit(ui_rect, (0, 0))

        ui_line = pygame.Surface((screen.get_width(), 4))
        ui_line.fill(L_UI)
        screen.blit(ui_line, (0, 44))
    
        screen.blit(font.render(f"HP: {player.health}/{player.max_health}", True, WHITE), (0, 0))
        screen.blit(font.render(f"Money: {money}", True, WHITE), (0, 16))
    
        bossbar_base = pygame.Surface((screen.get_width() // 1.75, 16))
        bossbar_base.fill(D_GREY)
        screen.blit(bossbar_base, (120, 16))
    
        bossbar_val = pygame.Surface((abs(int((screen.get_width() // 1.75 - 20)/boss.max_health * boss.health)), 12))
        bossbar_val.fill(L_GREY)
        screen.blit(bossbar_val, (130, 18))
    
        bossbar_name_outline = boss_outline_font.render(boss.name, True, boss.alt_colour)
        screen.blit(bossbar_name_outline, (120 + screen.get_width() // 3.5 - (bossbar_name_outline.get_width()//2), -2))
    
        bossbar_name = boss_font.render(boss.name, True, boss.colour)
        screen.blit(bossbar_name, (120 + screen.get_width() // 3.5 - (bossbar_name.get_width()//2), 0))

        if hasattr(boss, "bullets"):
            bullet_text = font.render(f"Bullets: {boss.bullets}", True, WHITE)
            screen.blit(bullet_text, (boss.rect.x, boss.rect.y - 32))
        
        damage_rect = pygame.Surface((screen.get_width(), screen.get_height()), pygame.SRCALPHA)
        damage_rect.fill((255, 0, 0, redness))
        screen.blit(damage_rect, (0, 0))

        if player not in fight_group:
            pygame.mixer.music.stop()
            custom = False
            random_bosses = False
            if player.health > 0:
                game_state = "Treasure"
            else:
                game_state = "Game Over"
            player.health = player.max_health
            player.ult_used = False
            player.used_final_stand = False
            for i in fight_group:
                i.abort()
            fight_group.add(player, layer=3)
            boss = None
            reset_bosses()
            player.rect.center = (16, 464)
    
        pygame.display.flip()
        clock.tick(FPS)

    if game_state == "Upgrades":
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    game_state = "Menu"
                if event.key == pygame.K_UP:
                    for x in dex(visible_upgrades):
                        visible_upgrades[x] += 1
                        if visible_upgrades[x] >= len(upgrades):
                            visible_upgrades[x] = 0
                        if visible_upgrades[x] < 0:
                            visible_upgrades[x] = len(upgrades) - 1
                if event.key == pygame.K_DOWN:
                    for x in dex(visible_upgrades):
                        visible_upgrades[x] -= 1
                        if visible_upgrades[x] >= len(upgrades):
                            visible_upgrades[x] = 0
                        if visible_upgrades[x] < 0:
                            visible_upgrades[x] = len(upgrades) - 1
                if event.key == pygame.K_1:
                    if money >= int(upgrades[visible_upgrades[0]]["cost"]) * (1.5 ** upgrades[visible_upgrades[0]]["level"]) and upgrades[visible_upgrades[0]]["level"] < upgrades[visible_upgrades[0]]["max_level"]:
                        money -= int(int(upgrades[visible_upgrades[0]]["cost"]) * (1.5 ** upgrades[visible_upgrades[0]]["level"]))
                        upgrades[visible_upgrades[0]]["level"] += 1
                        money_display = recalc_money()
                        upgrades[visible_upgrades[0]]["effect"]()
                        save_progress()
                if event.key == pygame.K_2:
                    if money >= int(upgrades[visible_upgrades[1]]["cost"]) * (1.5 ** upgrades[visible_upgrades[1]]["level"]) and upgrades[visible_upgrades[1]]["level"] < upgrades[visible_upgrades[1]]["max_level"]:
                        money -= int(int(upgrades[visible_upgrades[1]]["cost"]) * (1.5 ** upgrades[visible_upgrades[1]]["level"]))
                        upgrades[visible_upgrades[1]]["level"] += 1
                        money_display = recalc_money()
                        upgrades[visible_upgrades[1]]["effect"]()
                        save_progress()
                if event.key == pygame.K_3:
                    if money >= int(upgrades[visible_upgrades[2]]["cost"]) * (1.5 ** upgrades[visible_upgrades[2]]["level"]) and upgrades[visible_upgrades[2]]["level"] < upgrades[visible_upgrades[2]]["max_level"]:
                        money -= int(int(upgrades[visible_upgrades[2]]["cost"]) * (1.5 ** upgrades[visible_upgrades[2]]["level"]))
                        upgrades[visible_upgrades[2]]["level"] += 1
                        money_display = recalc_money()
                        upgrades[visible_upgrades[2]]["effect"]()
                        save_progress()
                if event.key == pygame.K_4:
                    if money >= int(upgrades[visible_upgrades[3]]["cost"]) * (1.5 ** upgrades[visible_upgrades[3]]["level"]) and upgrades[visible_upgrades[3]]["level"] < upgrades[visible_upgrades[3]]["max_level"]:
                        money -= int(int(upgrades[visible_upgrades[3]]["cost"]) * (1.5 ** upgrades[visible_upgrades[3]]["level"]))
                        upgrades[visible_upgrades[3]]["level"] += 1
                        money_display = recalc_money()
                        upgrades[visible_upgrades[3]]["effect"]()
                        save_progress()
                if event.key == pygame.K_5:
                    if money >= int(upgrades[visible_upgrades[4]]["cost"]) * (1.5 ** upgrades[visible_upgrades[4]]["level"]) and upgrades[visible_upgrades[4]]["level"] < upgrades[visible_upgrades[4]]["max_level"]:
                        money -= int(int(upgrades[visible_upgrades[4]]["cost"]) * (1.5 ** upgrades[visible_upgrades[4]]["level"]))
                        upgrades[visible_upgrades[4]]["level"] += 1
                        money_display = recalc_money()
                        upgrades[visible_upgrades[4]]["effect"]()
                        save_progress()
        
        screen.fill(BG)
    
        screen.blit(title_font.render("Upgrades", True, WHITE), (0, 0))
        screen.blit(subtitle_font.render(f"v{game_version}: {update_name}", True, WHITE), (0, 48))
        screen.blit(note_font.render("Press ESC to return to Menu!", True, WHITE), (0, 88))
        screen.blit(note_font.render(f"Money: {money_display}", True, WHITE), (0, 112))
        cost_statement = ""

        y = 144
        num = 1
        for u in visible_upgrades:
            cost = "000" + str(int(int(upgrades[u]["cost"]) * (1.5 ** upgrades[u]["level"])))
            cost_statement = ""
            if int(list(cost)[-1]) > 0: cost_statement += f"{int(list(cost)[-1])} CP "
            if int(list(cost)[-2]) > 0: cost_statement += f"{int(list(cost)[-2])} SP "
            if int(list(cost)[-3]) > 0: cost_statement += f"{int(list(cost)[-3])} GP "
            if int(list(cost)[-4]) > 0: cost_statement += f"{int(list(cost)[-4])} PP "
            screen.blit(note_font.render(f"{upgrades[u]["name"]} | Lv. {upgrades[u]["level"]}/{upgrades[u]["max_level"]} | {cost_statement}", True, WHITE), (24, y))
            screen.blit(note_font.render(f"Press {num} to Buy.", True, WHITE), (24, y + 24))
            y += 64
            num += 1
    
        pygame.display.flip()
        clock.tick(FPS)

    if game_state == "Custom Mode":
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    custom = False
                    reset_bosses()
                    custom_boss_sequence = []
                    game_state = "Menu"
                if event.key == pygame.K_SPACE and len(custom_boss_sequence) > 0:
                    if save_data["class_selected"]:
                        game_state = "Fight"
                        pygame.mixer.music.load("Assets/Audio/boss.mp3")
                        pygame.mixer.music.play(-1)
                        player.health = player.max_health
                    else: game_state = "Class Select"
                if event.key == pygame.K_UP:
                    for x in dex(visible_bosses):
                        visible_bosses[x] += 1
                        if visible_bosses[x] >= len(boss_list):
                            visible_bosses[x] = 0
                        if visible_bosses[x] < 0:
                            visible_bosses[x] = len(boss_list) - 1
                if event.key == pygame.K_DOWN:
                    for x in dex(visible_bosses):
                        visible_bosses[x] -= 1
                        if visible_bosses[x] >= len(boss_list):
                            visible_bosses[x] = 0
                        if visible_bosses[x] < 0:
                            visible_bosses[x] = len(boss_list) - 1
                if event.key == pygame.K_LEFT and len(custom_boss_sequence) > 0:
                    custom_boss_sequence.append(custom_boss_sequence.pop(0))
                if event.key == pygame.K_RIGHT and len(custom_boss_sequence) > 0:
                    custom_boss_sequence.insert(0, custom_boss_sequence.pop(-1))
                if event.key == pygame.K_BACKSPACE:
                    if len(custom_boss_sequence) > 0:
                        custom_boss_sequence.pop(-1)
                if event.key == pygame.K_DELETE:
                    if len(custom_boss_sequence) > 0:
                        custom_boss_sequence.pop(0)
                if event.key == pygame.K_1:
                    if boss_list[visible_bosses[0]] not in custom_boss_sequence:
                        custom_boss_sequence.append(boss_list[visible_bosses[0]])
                if event.key == pygame.K_2:
                    if boss_list[visible_bosses[1]] not in custom_boss_sequence:
                        custom_boss_sequence.append(boss_list[visible_bosses[1]])
                if event.key == pygame.K_3:
                    if boss_list[visible_bosses[2]] not in custom_boss_sequence:
                        custom_boss_sequence.append(boss_list[visible_bosses[2]])
                if event.key == pygame.K_4:
                    if boss_list[visible_bosses[3]] not in custom_boss_sequence:
                        custom_boss_sequence.append(boss_list[visible_bosses[3]])
                if event.key == pygame.K_5:
                    if boss_list[visible_bosses[4]] not in custom_boss_sequence:
                        custom_boss_sequence.append(boss_list[visible_bosses[4]])
                if event.key == pygame.K_6:
                    if boss_list[visible_bosses[5]] not in custom_boss_sequence:
                        custom_boss_sequence.append(boss_list[visible_bosses[5]])
                if event.key == pygame.K_7:
                    if boss_list[visible_bosses[6]] not in custom_boss_sequence:
                        custom_boss_sequence.append(boss_list[visible_bosses[6]])
                if event.key == pygame.K_8:
                    if boss_list[visible_bosses[7]] not in custom_boss_sequence:
                        custom_boss_sequence.append(boss_list[visible_bosses[7]])
                if event.key == pygame.K_9:
                    if boss_list[visible_bosses[8]] not in custom_boss_sequence:
                        custom_boss_sequence.append(boss_list[visible_bosses[8]])
                if event.key == pygame.K_0:
                    if boss_list[visible_bosses[9]] not in custom_boss_sequence:
                        custom_boss_sequence.append(boss_list[visible_bosses[9]])

        screen.fill(BG)

        bosses_text = ", ".join(f"{n}. {boss.name}" for n, boss in enumerate(custom_boss_sequence, start=1) )

        for line_number, line in enumerate(wrap_text(bosses_text, note_font, 180)):
            screen.blit(note_font.render(line, True, WHITE), (300, 100 + line_number * 24))

        for line_number, line in enumerate(boss_list[i] for i in visible_bosses):
            screen.blit(note_font.render(line.name, True, WHITE), (20, 100 + line_number * 24))

        screen.blit(title_font.render("Custom Mode", True, WHITE), (0, 0))
        screen.blit(subtitle_font.render(f"v{game_version}: {update_name}", True, WHITE), (0, 48))

        pygame.display.flip()
        clock.tick(FPS)
    
    if game_state == "Settings":
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN and not binding:
                if event.key == pygame.K_ESCAPE:
                    game_state = "Menu"
            if event.type == pygame.KEYDOWN and binding:
                keybinds[bind_key] = pygame.key.name(event.key)
                binding = False
                bind_key = None
        
        screen.fill(BG)

        screen.blit(title_font.render(f"Settings - {setting_state}", True, WHITE), (0, 0))
        screen.blit(subtitle_font.render(f"v{game_version}: {update_name}", True, WHITE), (0, 48))
        screen.blit(note_font.render("Press ESC to return to Menu!", True, WHITE), (0, 88))

        pygame.draw.line(screen, WHITE, (0, 116), (screen.get_width(), 116), 2)
        pygame.draw.line(screen, WHITE, (108, 116), (108, screen.get_height()), 2)
        pygame.draw.rect(screen, UI, (0, 118, 108, screen.get_height()))

        settings_group.update()
        settings_group.draw(screen)

        if setting_state == "Main":
            main_settings_group.update()
            main_settings_group.draw(screen)
            screen.blit(note_font.render(f"Shot Volume: {shot_sound.get_volume():.1f}", True, WHITE), (150, 140))
            screen.blit(note_font.render(f"Super Volume: {blast_sound.get_volume():.1f}", True, WHITE), (150, 164))
            screen.blit(note_font.render(f"Ultimate Volume: {heal_sound.get_volume():.1f}", True, WHITE), (150, 188))
            screen.blit(note_font.render(f"Hurt Volume: {hurt_sound.get_volume():.1f}", True, WHITE), (150, 212))
            screen.blit(note_font.render(f"Dodge Volume: {dodge_sound.get_volume():.1f}", True, WHITE), (150, 236))
            screen.blit(note_font.render(f"BGM Volume: {pygame.mixer.music.get_volume():.1f}", True, WHITE), (150, 260))

        if setting_state == "Controls":
            controls_group.empty()
            for key, value in keybinds.items():
                controls_group.add(TextButton((120, 142 + list(keybinds.keys()).index(key) * 28), f"{key}: {value}", note_font, WHITE, L_UI, hover_colour=UI, effect=lambda k=key: activate_binding(k)))
            controls_group.update()
            controls_group.draw(screen)
            if binding:
                screen.blit(note_font.render(f"Press a key to bind to {bind_key}.", True, WHITE), (120, 120))
            else:
                screen.blit(note_font.render("Click a keybind to change it.", True, WHITE), (120, 120))

        if setting_state == "Guide":
            screen.blit(subtitle_font.render("Guide:", True, WHITE), (120, 120))
            screen.blit(note_font.render("The Dungeon Lurks is a Roguelite 2d Boss", True, WHITE), (120, 152))
            screen.blit(note_font.render("Rush Shooter where you venture through a", True, WHITE), (120, 176))
            screen.blit(note_font.render("dungeon, upgrading your player between runs.", True, WHITE), (120, 200))
            
        if setting_state == "Credits":
            screen.blit(subtitle_font.render("Credits:", True, WHITE), (120, 120))
            screen.blit(note_font.render("Game made by Eli Steele", True, WHITE), (120, 156))
            screen.blit(note_font.render("Music made by Eli Steele", True, WHITE), (120, 180))
            screen.blit(note_font.render("Art made by Eli Steele", True, WHITE), (120, 204))
            screen.blit(note_font.render("Make sure to check out Shackles too!", True, WHITE), (120, 408))
            screen.blit(pygame.transform.scale(pygame.image.load("Assets/Images/shackles_icon.png").convert_alpha(), (32, 32)), (460, 396))
            screen.blit(note_font.render("Thank you for playing!", True, WHITE), (120, 432))
            screen.blit(note_font.render("Originally Created on the 16th October 2026", True, WHITE), (120, 456))
        
        if setting_state == "Mods":
            mod_settings_group.update()
            mod_settings_group.draw(screen)
            screen.blit(subtitle_font.render("Mods (WIP):", True, WHITE), (120, 120))

        pygame.display.flip()
        clock.tick(FPS)
    
    if game_state == "Class Select":
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
        
        screen.fill(BG)

        screen.blit(title_font.render("SELECT A CLASS", True, WHITE), (4, 4))
        
        if not chosen:
            for num, clss in enumerate(sample(classes, k=3)):
                class_select_group.add(IconButton((70 + num * 200, 240), f"Assets/Images/{clss.lower()}_icon.png", (96, 96), effect=lambda clss=clss: select_class(clss)))
                chos_3.append(clss)
            chosen = True
        
        class_select_group.update()
        class_select_group.draw(screen)

        ct1 = mid_font.render(chos_3[0], True, WHITE)
        screen.blit(ct1, (70 - ct1.get_width()//2, 320))
        ct2 = mid_font.render(chos_3[1], True, WHITE)
        screen.blit(ct2, (270 - ct2.get_width()//2, 320))
        ct3 = mid_font.render(chos_3[2], True, WHITE)
        screen.blit(ct3, (470 - ct3.get_width()//2, 320))

        pygame.display.flip()
        clock.tick(FPS)

    if game_state == "Mod Maker":
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            
        screen.fill(BG)

        pygame.draw.rect(screen, UI, (0, 0, 108, 480))
        pygame.draw.line(screen, WHITE, (108, 0), (108, 480), 2)

        for line, name in enumerate(mod_maker_states):
            screen.blit(note_font.render(name.upper(), True, WHITE), (4, 104 + line * 128))
        
        screen.blit(title_font.render(active_mod.name, True, WHITE), (120, 4))

        mod_maker_group.update()
        mod_maker_group.draw(screen)

        if mod_maker_state == "Home":
            home_mod_group.update()
            home_mod_group.draw(screen)

            screen.blit(subtitle_font.render(active_mod.creation_data[2], True, WHITE), (120, 88))
            screen.blit(subtitle_font.render(str(active_mod.creation_data[1]), True, WHITE), (120, 168))
            screen.blit(subtitle_font.render(active_mod.creation_data[0], True, WHITE), (120, 248))

            for line_number, line in enumerate(wrap_text(active_mod.creation_data[3], subtitle_font, 360)):
                screen.blit(subtitle_font.render(line, True, WHITE), (120, 328 + line_number * 24))

        pygame.display.flip()
        clock.tick(FPS)

    if game_state == "Game Over":
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYUP:
                if event.key == pygame.K_ESCAPE:
                    save_progress()
                    score = 0
                    game_state = "Menu"
        
        screen.fill(BG)

        game_over_text = title_font.render("GAME OVER", True, RED)
        screen.blit(game_over_text, (280 - (game_over_text.get_width() // 2), 8))
        score_text = subtitle_font.render(f"SCORE: {score}", True, WHITE)
        screen.blit(score_text, (280 - (score_text.get_width() // 2), 108))
        continue_text = mid_font.render("Press ESC to go back to the Menu", True, WHITE)
        screen.blit(continue_text, (280 - (continue_text.get_width() // 2), 240))
    
        pygame.display.flip()
        clock.tick(FPS)

    if game_state == "Treasure":
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYUP:
                if event.key == pygame.K_ESCAPE:
                    receive_money(max(0, score // 100))
                    save_data["bonuses_unlocked"] = True
                    save_progress()
                    score = 0
                    game_state = "Menu"
        
        screen.fill(BG)

        game_over_text = title_font.render("DUNGEON CLEARED!", True, GREEN)
        screen.blit(game_over_text, (280 - (game_over_text.get_width() // 2), 8))

        score_text = subtitle_font.render(f"SCORE: {score}", True, WHITE)
        screen.blit(score_text, (280 - (score_text.get_width() // 2), 108))

        money_text = subtitle_font.render(f"REWARD: ${max(0, score // 100)}", True, YELLOW)
        screen.blit(money_text, (280 - (money_text.get_width() // 2), 196))

        continue_text = mid_font.render("Press ESC to go back to the Menu", True, WHITE)
        screen.blit(continue_text, (280 - (continue_text.get_width() // 2), 400))
    
        pygame.display.flip()
        clock.tick(FPS)

save_data["copper"] = money % 10
save_data["silver"] = (money % 100) // 10
save_data["gold"] = (money % 1000) // 100
save_data["platinum"] = money // 1000

for u in upgrades:
    for i in save_data["upgrades"]:
        if i == u["name"]:
            save_data["upgrades"][u["name"]] = u["level"]

if reset:
    reset_progress()
else:
    save_progress()

pygame.time.wait(500)
pygame.quit()