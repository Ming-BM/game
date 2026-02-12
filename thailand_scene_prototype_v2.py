import pygame
import sys
import os

pygame.init()

TOTAL_SCENES = 5

# 游戏设置
SCENE_WIDTH = 2000  # 场景宽度（比原来大1倍）
WINDOW_WIDTH = 1000  # 窗口可视宽度
WINDOW_HEIGHT = 600
FPS = 60



# 泰国主题颜色
SKY_BLUE = (135, 206, 250)  # 热带蓝天
SAND_COLOR = (238, 214, 175)  # 沙滩色
SAND_DARK = (210, 180, 140)  # 深沙色
PLATFORM_COLOR = (194, 178, 128)  # 木板色
SUN_COLOR = (255, 220, 0)  # 太阳
OCEAN_BLUE = (0, 119, 190)  # 海洋色
PALM_GREEN = (34, 139, 34)  # 棕榈树绿
PALM_BROWN = (101, 67, 33)  # 树干棕

# 角色颜色
SKIN = (255, 220, 177)
HAIR_BROWN = (101, 67, 33)
SHIRT_BLUE = (65, 105, 225)
PANTS_BROWN = (139, 90, 43)
RED = (255, 0, 0)
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)

# 螃蟹颜色
CRAB_RED = (220, 20, 60)
CRAB_ORANGE = (255, 140, 0)
CRAB_DARK = (178, 34, 34)

class Camera:
    """摄像机系统 - 跟随玩家"""
    def __init__(self):
        self.x = 0
    
    def update(self, player):
        # 摄像机跟随玩家，但不超出场景边界
        self.x = player.x - WINDOW_WIDTH // 3
        if self.x < 0:
            self.x = 0
        if self.x > SCENE_WIDTH - WINDOW_WIDTH:
            self.x = SCENE_WIDTH - WINDOW_WIDTH

def load_background(image_path, target_width, target_height):
    """
    加载背景图片，按高度缩放，保持宽高比
    配合居中显示方案使用
    """
    try:
        if not os.path.exists(image_path):
            print(f"⚠️ 背景图片不存在: {image_path}")
            return None
        
        background = pygame.image.load(image_path).convert()
        print(f"✅ 成功加载背景: {image_path}")
        
        original_width = background.get_width()
        original_height = background.get_height()
        print(f"   原始尺寸: {original_width}x{original_height}")
        
        # 按高度缩放，保持宽高比
        scale_ratio = target_height / original_height
        new_width = int(original_width * scale_ratio)
        new_height = target_height
        
        print(f"   缩放比例: {scale_ratio:.3f}")
        print(f"   缩放后: {new_width}x{new_height}")
        
        # 缩放
        background = pygame.transform.scale(background, (new_width, new_height))
        
        return background
    
    except Exception as e:
        print(f"❌ 加载背景失败: {e}")
        return None

class Player:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.width = 64
        self.height = 64
        self.speed = 5
        self.vel_y = 0
        self.vel_x = 0
        self.jumping = False
        self.on_ground = False
        self.facing_right = True
        self.alive = True
    
    def draw_pixel_art(self, screen, camera_x):
        """绘制16x16像素角色"""
        pixel_size = 4
        
        hero = [
            [0,0,0,0,2,2,2,2,2,2,0,0,0,0,0,0],
            [0,0,0,2,2,2,2,2,2,2,2,2,0,0,0,0],
            [0,0,2,1,1,1,5,1,1,5,1,1,2,0,0,0],
            [0,0,2,1,1,1,1,1,1,1,1,1,2,0,0,0],
            [0,0,0,1,1,5,5,5,5,5,5,1,0,0,0,0],
            [0,0,0,1,1,1,1,1,1,1,1,1,0,0,0,0],
            [0,0,0,0,1,1,1,7,7,1,1,0,0,0,0,0],
            [0,0,0,0,3,3,3,3,3,3,3,0,0,0,0,0],
            [0,0,0,3,3,3,3,3,3,3,3,3,0,0,0,0],
            [0,0,3,3,1,3,3,3,3,1,3,3,3,0,0,0],
            [0,0,3,3,3,3,3,3,3,3,3,3,3,0,0,0],
            [0,0,0,3,3,4,4,4,4,4,4,3,0,0,0,0],
            [0,0,0,0,4,4,4,0,0,4,4,4,0,0,0,0],
            [0,0,0,4,4,4,0,0,0,0,4,4,4,0,0,0],
            [0,0,0,6,6,0,0,0,0,0,0,6,6,0,0,0],
            [0,0,6,6,6,0,0,0,0,0,0,6,6,6,0,0],
        ]
        
        colors = {
            1: SKIN, 2: HAIR_BROWN, 3: SHIRT_BLUE,
            4: PANTS_BROWN, 5: BLACK, 6: RED, 7: (255, 100, 100)
        }
        
        # 计算屏幕位置（考虑摄像机偏移）
        screen_x = self.x - camera_x
        
        for row in range(16):
            for col in range(16):
                if hero[row][col] != 0:
                    draw_col = 15 - col if not self.facing_right else col
                    color = colors[hero[row][col]]
                    pygame.draw.rect(screen, color,
                                   (screen_x + draw_col * pixel_size,
                                    self.y + row * pixel_size,
                                    pixel_size, pixel_size))
    
    def update(self, platforms, pits):
        if not self.alive:
            return
        
        # 重力
        self.vel_y += 0.8
        if self.vel_y > 15:
            self.vel_y = 15
        
        # 移动
        self.x += self.vel_x
        self.y += self.vel_y
        
        # 边界检测（左边界和右边界）
        if self.x < 0:
            self.x = 0
        if self.x > SCENE_WIDTH - self.width:
            self.x = SCENE_WIDTH - self.width
        
        # 碰撞检测 - 平台
        self.on_ground = False
        for platform in platforms:
            if (self.x < platform.x + platform.width and
                self.x + self.width > platform.x and
                self.y + self.height > platform.y and
                self.y + self.height < platform.y + 20):
                self.y = platform.y - self.height
                self.vel_y = 0
                self.on_ground = True
                self.jumping = False
        
        # 检测掉入陷阱
        for pit in pits:
            if (self.x + self.width > pit['x'] and
                self.x < pit['x'] + pit['width'] and
                self.y + self.height >= pit['y']):
                self.alive = False
        
        # 掉出屏幕底部
        if self.y > WINDOW_HEIGHT:
            self.alive = False

class Crab:
    """螃蟹敌人"""
    def __init__(self, x, y, move_range=150):
        self.x = x
        self.y = y
        self.start_x = x
        self.width = 48
        self.height = 48
        self.vel_x = 1.5
        self.move_range = move_range
        self.animation_frame = 0
    
    def draw_pixel_art(self, screen, camera_x):
        """绘制16x16像素螃蟹"""
        pixel_size = 3
        
        # 螃蟹像素画
        crab = [
            [0,0,5,0,0,0,0,0,0,0,0,0,5,0,0,0],  # 眼睛梗
            [0,0,5,0,0,0,0,0,0,0,0,0,5,0,0,0],
            [0,0,6,0,0,0,0,0,0,0,0,0,6,0,0,0],  # 眼球
            [0,0,0,1,1,1,1,1,1,1,1,1,0,0,0,0],  # 身体顶部
            [0,1,1,2,2,1,1,1,1,1,2,2,1,1,0,0],
            [1,1,2,2,2,2,1,1,1,2,2,2,2,1,1,0],
            [1,2,2,2,2,2,2,1,2,2,2,2,2,2,1,0],
            [1,1,2,2,2,2,2,2,2,2,2,2,2,1,1,0],
            [0,1,1,2,2,2,2,2,2,2,2,2,1,1,0,0],
            [0,0,1,1,1,2,2,2,2,2,1,1,1,0,0,0],
            [0,3,3,0,1,1,1,1,1,1,1,0,3,3,0,0],  # 钳子
            [3,3,3,3,0,0,0,0,0,0,0,3,3,3,3,0],
            [0,3,3,0,0,0,0,0,0,0,0,0,3,3,0,0],
            [0,0,4,4,0,0,0,0,0,0,4,4,0,0,0,0],  # 腿
            [0,4,4,0,0,0,0,0,0,0,0,4,4,0,0,0],
            [4,4,0,0,0,0,0,0,0,0,0,0,4,4,0,0],
        ]
        
        colors = {
            1: CRAB_RED, 2: CRAB_ORANGE, 3: CRAB_DARK,
            4: CRAB_RED, 5: BLACK, 6: WHITE
        }
        
        # 计算屏幕位置
        screen_x = self.x - camera_x
        
        for row in range(16):
            for col in range(16):
                if crab[row][col] != 0:
                    color = colors[crab[row][col]]
                    pygame.draw.rect(screen, color,
                                   (screen_x + col * pixel_size,
                                    self.y + row * pixel_size,
                                    pixel_size, pixel_size))
    
    def update(self):
        self.x += self.vel_x
        # 在指定范围内来回移动
        if self.x > self.start_x + self.move_range or self.x < self.start_x:
            self.vel_x *= -1
    
    def check_collision(self, player):
        """检测与玩家的碰撞"""
        if not player.alive:
            return False
        
        return (player.x < self.x + self.width - 10 and
                player.x + player.width > self.x + 10 and
                player.y < self.y + self.height - 10 and
                player.y + player.height > self.y + 10)

class Bride:
    """新娘 - 24x24像素画，面朝左，带光晕"""
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.width = 72  # 24*3
        self.height = 72
        self.sparkle_timer = 0
    
    def draw_pixel_art(self, screen, camera_x):
        """绘制新娘像素画"""
        screen_x = self.x - camera_x
        if -100 < screen_x < WINDOW_WIDTH + 100:
            pixel_size = 3
            
            # 24x24新娘像素画 - 面朝左
            bride = [
                [0,0,0,0,0,9,9,9,9,9,9,9,9,9,0,0,0,0,0,0,0,0,0,0],
                [0,0,0,9,9,9,9,9,9,9,9,9,9,9,9,9,0,0,0,0,0,0,0,0],
                [0,0,9,9,9,2,2,2,2,2,2,2,9,9,9,9,9,0,0,0,0,0,0,0],
                [0,9,9,9,2,2,2,2,2,2,2,2,2,9,9,9,9,9,0,0,0,0,0,0],
                [0,9,9,2,2,2,2,2,2,2,2,2,2,2,9,9,9,9,0,0,0,0,0,0],
                [0,9,2,2,2,2,2,2,2,2,2,2,2,2,2,9,9,9,0,0,0,0,0,0],
                [0,9,2,1,1,1,1,1,5,5,1,1,1,1,1,2,9,0,0,0,0,0,0,0],
                [0,9,2,1,1,1,1,1,5,5,1,1,1,1,1,2,9,0,0,0,0,0,0,0],
                [0,9,2,1,1,1,1,1,1,1,1,1,1,1,1,2,9,0,0,0,0,0,0,0],
                [0,9,2,1,7,7,7,1,1,1,1,1,1,1,1,2,9,0,0,0,0,0,0,0],
                [0,9,2,2,1,1,1,1,1,1,1,1,1,1,2,2,9,0,0,0,0,0,0,0],
                [0,9,9,2,2,2,2,1,1,1,1,2,2,2,2,9,9,0,0,0,0,0,0,0],
                [0,0,9,9,9,2,2,2,2,2,2,2,9,9,9,9,0,0,0,0,0,0,0,0],
                [0,0,0,6,6,6,6,6,6,6,6,6,6,6,6,0,0,0,0,0,0,0,0,0],
                [0,0,6,6,6,6,6,6,6,6,6,6,6,6,6,6,0,0,0,0,0,0,0,0],
                [0,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,0,0,0,0,0,0,0],
                [6,6,6,6,1,6,6,6,6,6,6,6,6,1,6,6,6,6,0,0,0,0,0,0],
                [6,6,6,6,6,6,6,8,8,8,8,6,6,6,6,6,6,6,0,0,0,0,0,0],
                [6,6,6,6,6,6,8,8,8,8,8,8,6,6,6,6,6,6,6,0,0,0,0,0],
                [0,6,6,6,6,6,8,8,4,4,8,8,6,6,6,6,6,6,0,0,0,0,0,0],
                [0,6,6,6,6,6,6,8,8,8,8,6,6,6,6,6,6,0,0,0,0,0,0,0],
                [0,0,6,6,6,6,6,6,6,6,6,6,6,6,6,6,0,0,0,0,0,0,0,0],
                [0,0,0,6,6,6,6,6,0,0,6,6,6,6,6,0,0,0,0,0,0,0,0,0],
                [0,0,0,0,6,6,6,0,0,0,0,6,6,6,0,0,0,0,0,0,0,0,0,0],
            ]
            
            colors = {
                1: (255, 220, 200),  # 肤色
                2: (101, 67, 33),    # 深棕色头发
                4: (255, 215, 0),    # 金色花蕊
                5: (80, 40, 40),     # 深色眼睛
                6: (255, 255, 255),  # 白色婚纱
                7: (255, 150, 150),  # 粉色嘴唇
                8: (255, 192, 203),  # 粉色捧花
                9: (255, 250, 240),  # 浅白色头纱
            }
            
            # 绘制新娘像素画
            for row in range(24):
                for col in range(24):
                    if bride[row][col] != 0:
                        color = colors[bride[row][col]]
                        pygame.draw.rect(screen, color,
                                       (screen_x + col * pixel_size, 
                                        self.y + row * pixel_size, 
                                        pixel_size, pixel_size))
            
            # 光晕效果
            self.sparkle_timer += 1
            sparkle_positions = [(-20, -15), (85, -15), (-20, 40), (85, 40)]
            
            for i, (offset_x, offset_y) in enumerate(sparkle_positions):
                alpha = abs((self.sparkle_timer + i * 20) % 60 - 30)
                sparkle_size = 3 + (alpha // 10)
                pygame.draw.circle(screen, (255, 215, 0), 
                                 (int(screen_x + self.width//2 + offset_x), 
                                  int(self.y + self.height//2 + offset_y)), 
                                 sparkle_size)
            
            # 脚下花瓣
            petal_color = (255, 182, 193)
            for px, py in [(10, 75), (25, 78), (40, 76), (55, 79)]:
                pygame.draw.ellipse(screen, petal_color, (screen_x + px, self.y + py, 8, 6))
    
    def is_near(self, player_x):
        distance = abs(player_x - self.x)
        return distance < 100
    
class Guest:
    """婚礼宾客NPC - 装饰性，不可碰撞"""
    def __init__(self, x, y, color_type='blue'):
        self.x = x
        self.y = y
        self.width = 48
        self.height = 48
        self.color_type = color_type  # 'blue', 'pink', 'green'
    
    def draw_pixel_art(self, screen, camera_x):
        """绘制宾客像素画"""
        screen_x = self.x - camera_x
        if -100 < screen_x < WINDOW_WIDTH + 100:
            pixel_size = 3
            
            # 简单的宾客像素画
            guest = [
                [0,0,0,0,2,2,2,2,2,2,0,0,0,0,0,0],
                [0,0,0,2,2,2,2,2,2,2,2,2,0,0,0,0],
                [0,0,2,1,1,1,5,1,1,5,1,1,2,0,0,0],
                [0,0,2,1,1,1,1,1,1,1,1,1,2,0,0,0],
                [0,0,0,1,1,1,1,1,1,1,1,1,0,0,0,0],
                [0,0,0,1,1,5,5,5,5,5,5,1,0,0,0,0],
                [0,0,0,0,1,1,1,1,1,1,1,0,0,0,0,0],
                [0,0,0,0,3,3,3,3,3,3,3,0,0,0,0,0],
                [0,0,0,3,3,3,3,3,3,3,3,3,0,0,0,0],
                [0,0,3,3,1,3,3,3,3,1,3,3,3,0,0,0],
                [0,0,3,3,3,3,3,3,3,3,3,3,3,0,0,0],
                [0,0,0,3,3,4,4,4,4,4,4,3,0,0,0,0],
                [0,0,0,0,4,4,4,0,0,4,4,4,0,0,0,0],
                [0,0,0,4,4,4,0,0,0,0,4,4,4,0,0,0],
                [0,0,0,6,6,0,0,0,0,0,0,6,6,0,0,0],
                [0,0,6,6,6,0,0,0,0,0,0,6,6,6,0,0],
            ]
            
            # 根据类型选择衣服颜色
            if self.color_type == 'blue':
                shirt_color = (65, 105, 225)
            elif self.color_type == 'pink':
                shirt_color = (255, 182, 193)
            elif self.color_type == 'green':
                shirt_color = (60, 179, 113)
            else:
                shirt_color = (150, 150, 150)
            
            colors = {
                1: (255, 220, 200),  # 肤色
                2: (101, 67, 33),    # 头发
                3: shirt_color,      # 衣服
                4: (139, 90, 43),    # 裤子
                5: (100, 50, 50),    # 眼睛
                6: (50, 50, 50),     # 鞋子
            }
            
            for row in range(16):
                for col in range(16):
                    if guest[row][col] != 0:
                        color = colors[guest[row][col]]
                        pygame.draw.rect(screen, color,
                                       (screen_x + col * pixel_size, 
                                        self.y + row * pixel_size, 
                                        pixel_size, pixel_size))
                        
class Flower:
    """装饰花朵 - 地面装饰"""
    def __init__(self, x, y, flower_type='rose'):
        self.x = x
        self.y = y
        self.type = flower_type  # 'rose', 'tulip', 'sunflower'
        self.width = 24
        self.height = 24
    
    def draw(self, screen, camera_x):
        """绘制花朵"""
        screen_x = self.x - camera_x
        if -100 < screen_x < WINDOW_WIDTH + 100:
            pixel_size = 2
            
            if self.type == 'rose':
                flower = [
                    [0,0,0,4,4,4,4,0,0,0,0,0],
                    [0,0,4,1,1,1,1,4,0,0,0,0],
                    [0,4,1,1,1,1,1,1,4,0,0,0],
                    [0,4,1,1,2,2,1,1,4,0,0,0],
                    [4,1,1,2,2,2,2,1,1,4,0,0],
                    [4,1,2,2,2,2,2,2,1,4,0,0],
                    [0,4,1,2,2,2,2,1,4,0,0,0],
                    [0,0,4,1,1,1,1,4,0,0,0,0],
                    [0,0,0,4,4,4,4,0,0,0,0,0],
                    [0,0,0,0,3,3,0,0,0,0,0,0],
                    [0,0,0,0,3,3,0,0,0,0,0,0],
                    [0,0,0,5,5,5,5,0,0,0,0,0],
                ]
                colors = {
                    1: (220, 20, 60), 2: (255, 0, 0), 3: (34, 139, 34),
                    4: (139, 0, 0), 5: (0, 100, 0),
                }
            
            elif self.type == 'tulip':
                flower = [
                    [0,0,0,0,1,1,0,0,0,0,0,0],
                    [0,0,0,1,2,2,1,0,0,0,0,0],
                    [0,0,1,2,2,2,2,1,0,0,0,0],
                    [0,0,1,2,2,2,2,1,0,0,0,0],
                    [0,0,1,2,2,2,2,1,0,0,0,0],
                    [0,0,0,1,2,2,1,0,0,0,0,0],
                    [0,0,0,0,1,1,0,0,0,0,0,0],
                    [0,0,0,0,3,3,0,0,0,0,0,0],
                    [0,0,0,0,3,3,0,0,0,0,0,0],
                    [0,0,0,0,3,3,0,0,0,0,0,0],
                    [0,0,0,5,5,5,5,0,0,0,0,0],
                    [0,0,5,5,5,5,5,5,0,0,0,0],
                ]
                colors = {
                    1: (255, 105, 180), 2: (255, 182, 193), 3: (34, 139, 34), 5: (0, 128, 0),
                }
            
            else:  # sunflower
                flower = [
                    [0,0,4,4,4,4,4,4,0,0,0,0],
                    [0,4,4,1,1,1,1,4,4,0,0,0],
                    [4,4,1,1,2,2,1,1,4,4,0,0],
                    [4,1,1,2,2,2,2,1,1,4,0,0],
                    [4,1,2,2,2,2,2,2,1,4,0,0],
                    [4,1,2,2,2,2,2,2,1,4,0,0],
                    [4,1,1,2,2,2,2,1,1,4,0,0],
                    [0,4,4,1,1,1,1,4,4,0,0,0],
                    [0,0,0,0,3,3,0,0,0,0,0,0],
                    [0,0,0,0,3,3,0,0,0,0,0,0],
                    [0,0,0,5,5,5,5,0,0,0,0,0],
                    [0,0,5,5,5,5,5,5,0,0,0,0],
                ]
                colors = {
                    1: (255, 215, 0), 2: (139, 69, 19), 3: (34, 139, 34),
                    4: (255, 165, 0), 5: (0, 128, 0),
                }
            
            for row in range(len(flower)):
                for col in range(len(flower[0])):
                    if flower[row][col] != 0:
                        color = colors[flower[row][col]]
                        pygame.draw.rect(screen, color,
                                       (screen_x + col * pixel_size, 
                                        self.y + row * pixel_size, 
                                        pixel_size, pixel_size))
    
class Platform:
    def __init__(self, x, y, width, height):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
    
    def draw(self, screen, camera_x):
        """绘制木板平台"""
        screen_x = self.x - camera_x
        
        # 木板纹理
        wood_size = 32
        for i in range(0, self.width, wood_size):
            for j in range(0, self.height, wood_size):
                # 木板主体
                pygame.draw.rect(screen, PLATFORM_COLOR,
                               (screen_x + i, self.y + j, wood_size, wood_size))
                # 木纹线条
                pygame.draw.line(screen, SAND_DARK,
                               (screen_x + i, self.y + j + wood_size//2),
                               (screen_x + i + wood_size, self.y + j + wood_size//2), 2)
                # 边框
                pygame.draw.rect(screen, SAND_DARK,
                               (screen_x + i, self.y + j, wood_size, wood_size), 2)
                
def draw_dialogue_box(screen, text_lines, show_prompt=True):
    """
    绘制对话框
    text_lines: 文字列表，每个元素一行
    show_prompt: 是否显示"按ESC关闭"提示
    """
    # 对话框尺寸和位置
    box_width = 800
    box_height = 200
    box_x = (WINDOW_WIDTH - box_width) // 2
    box_y = WINDOW_HEIGHT - box_height - 50
    
    # 半透明黑色背景
    overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT))
    overlay.set_alpha(150)
    overlay.fill((0, 0, 0))
    screen.blit(overlay, (0, 0))
    
    # 对话框背景（白色）
    pygame.draw.rect(screen, (255, 255, 255), 
                    (box_x, box_y, box_width, box_height))
    # 边框（金色）
    pygame.draw.rect(screen, (255, 215, 0), 
                    (box_x, box_y, box_width, box_height), 5)
    
    # 装饰角（心形♥）
    corner_font = pygame.font.Font(None, 48)
    heart = corner_font.render("♥", True, (255, 100, 150))
    screen.blit(heart, (box_x + 20, box_y + 10))
    screen.blit(heart, (box_x + box_width - 50, box_y + 10))
    
    # 文字内容
    font = pygame.font.Font(None, 36)
    y_offset = box_y + 60
    
    for line in text_lines:
        text_surface = font.render(line, True, (50, 50, 50))
        text_rect = text_surface.get_rect(center=(WINDOW_WIDTH // 2, y_offset))
        screen.blit(text_surface, text_rect)
        y_offset += 40
    
    # 提示文字
    if show_prompt:
        hint_font = pygame.font.Font(None, 24)
        hint = hint_font.render("Press ESC to close", True, (150, 150, 150))
        screen.blit(hint, (box_x + box_width - 200, box_y + box_height - 30))

def draw_background(screen, camera_x, background_image=None):
    """
    绘制背景
    
    如果有背景图片，显示图片；否则用代码绘制
    """
    if background_image:
        # 第1步：填充蓝色背景
        screen.fill(SKY_BLUE)
        
        # 第2步：计算居中位置
        bg_width = background_image.get_width()
        bg_height = background_image.get_height()
        
        center_x = (WINDOW_WIDTH - bg_width) // 2
        center_y = (WINDOW_HEIGHT - bg_height) // 2
        
        # 第3步：居中绘制照片（固定不动）
        screen.blit(background_image, (center_x, center_y))
        
    else:
        # 代码绘制的后备背景
        screen.fill(SKY_BLUE)
        # 太阳、云朵等...
        
        # 太阳
        pygame.draw.circle(screen, SUN_COLOR, (850, 80), 50)
        pygame.draw.circle(screen, (255, 255, 200), (850, 80), 45)
        
        # 云朵（视差效果）
        cloud_offset = camera_x * 0.3
        for i in range(5):
            x = 200 + i * 400 - int(cloud_offset) % 2000
            y = 80 + (i % 2) * 40
            for j in range(3):
                pygame.draw.circle(screen, WHITE, (int(x + j * 25), y), 20)
        
        # 远处的海洋
        ocean_offset = camera_x * 0.5
        ocean_y = 400
        for i in range(-200, WINDOW_WIDTH + 200, 100):
            x = i - int(ocean_offset) % 100
            pygame.draw.arc(screen, OCEAN_BLUE, 
                           (x, ocean_y, 100, 50), 0, 3.14, 3)
        
        # 棕榈树
        tree_offset = camera_x * 0.6
        for i in range(3):
            tree_x = 300 + i * 600 - int(tree_offset) % 1800
            if -100 < tree_x < WINDOW_WIDTH + 100:
                pygame.draw.rect(screen, PALM_BROWN, (tree_x, 350, 20, 100))
                for j in range(5):
                    angle = j * 72
                    end_x = tree_x + 10 + 50 * pygame.math.Vector2(1, 0).rotate(angle).x
                    end_y = 350 + 50 * pygame.math.Vector2(1, 0).rotate(angle).y
                    pygame.draw.line(screen, PALM_GREEN, 
                                   (tree_x + 10, 350), (end_x, end_y), 8)
                    pygame.draw.circle(screen, PALM_GREEN, (int(end_x), int(end_y)), 15)

def draw_ground(screen, camera_x):
    """绘制沙滩地面"""
    ground_y = 500
    
    # 沙滩主体
    pygame.draw.rect(screen, SAND_COLOR, (0, ground_y, WINDOW_WIDTH, WINDOW_HEIGHT - ground_y))
    

    # 沙滩纹理（一些小点）
    for i in range(0, SCENE_WIDTH, 50):
        x = (i - int(camera_x)) % WINDOW_WIDTH
        # 检查是否在陷阱区域内
        is_in_pit = False
        for i in range(0, SCENE_WIDTH, 50):
            x = (i - int(camera_x)) % WINDOW_WIDTH
            for j in range(ground_y, WINDOW_HEIGHT, 30):
                if (i + j) % 5 == 0:
                    pygame.draw.circle(screen, SAND_DARK, (x, j), 2)
        
def draw_pits(screen, camera_x, pits):
    """单独绘制陷阱 - 在最上层"""
    ground_y = 500
    
    for pit in pits:
        screen_x = pit['x'] - camera_x
        if -200 < screen_x < WINDOW_WIDTH + 200:
            # ========== 陷阱效果（选择一种）==========
            
            # 选项1：马里奥风格空洞（推荐）⭐⭐⭐⭐⭐
            pygame.draw.rect(screen, SKY_BLUE, 
                           (screen_x, ground_y, pit['width'], WINDOW_HEIGHT - ground_y))
            # 左右边缘
            pygame.draw.rect(screen, SAND_DARK, 
                           (screen_x - 5, ground_y, 5, WINDOW_HEIGHT - ground_y))
            pygame.draw.rect(screen, SAND_DARK, 
                           (screen_x + pit['width'], ground_y, 5, WINDOW_HEIGHT - ground_y))
            

def draw_wedding_ground(screen, camera_x):
    """绘制婚礼草坪 - 草地质感优化版"""
    ground_y = 500
    
    # ========== 1. 绘制草坪主体（渐变绿色）==========
    for i in range(ground_y, WINDOW_HEIGHT):
        # 从深绿到浅绿的渐变
        ratio = (i - ground_y) / (WINDOW_HEIGHT - ground_y)
        
        # 深绿 (0, 120, 0) → 浅绿 (50, 180, 50)
        r = int(0 + ratio * 50)
        g = int(120 + ratio * 60)
        b = int(0 + ratio * 50)
        grass_color = (r, g, b)
        
        pygame.draw.line(screen, grass_color, (0, i), (WINDOW_WIDTH, i))
    
    # ========== 2. 草地纹理 - 深绿色的小草 ==========
    import random
    random.seed(42)  # 固定种子，草地不会乱动
    
    # 密集的小草效果
    for i in range(0, SCENE_WIDTH, 20):  # 间距20像素
        screen_x = (i - int(camera_x)) % WINDOW_WIDTH
        for j in range(ground_y + 5, WINDOW_HEIGHT, 15):  # 间距15像素
            if random.random() > 0.2:  # 80%概率绘制
                # 深绿色小草
                grass_shade = random.randint(0, 40)
                grass_dark = (0, 80 + grass_shade, 0)
                grass_height = random.randint(4, 10)
                
                # 绘制小草茎
                pygame.draw.line(screen, grass_dark, 
                               (screen_x, j), 
                               (screen_x, j - grass_height), 2)
                
                # 随机添加草叶尖（小点）
                if random.random() > 0.5:
                    pygame.draw.circle(screen, (0, 100 + grass_shade, 0),
                                     (screen_x, j - grass_height), 1)
    
    # ========== 3. 草丛簇（更真实的草地感）==========
    random.seed(100)
    for i in range(0, SCENE_WIDTH, 80):  # 每80像素一簇
        screen_x = (i - int(camera_x)) % WINDOW_WIDTH
        cluster_y = ground_y + random.randint(10, 30)
        
        if -50 < screen_x < WINDOW_WIDTH + 50:
            # 绘制草丛（多根草叶）
            for blade in range(5):
                offset_x = random.randint(-8, 8)
                blade_height = random.randint(8, 15)
                blade_color = (0, 100 + random.randint(0, 50), 0)
                
                pygame.draw.line(screen, blade_color,
                               (screen_x + offset_x, cluster_y),
                               (screen_x + offset_x - 2, cluster_y - blade_height), 2)
    
    # ========== 4. 中央走道（土路）==========
    path_y = ground_y
    path_color = (200, 170, 120)  # 淡棕色土路
    path_width = 350
    path_center = SCENE_WIDTH // 2
    path_left = path_center - path_width // 2
    
    # 计算走道在屏幕上的位置
    screen_path_left = path_left - int(camera_x)
    
    # 如果走道在可见范围内
    if -path_width < screen_path_left < WINDOW_WIDTH:
        # 走道主体
        pygame.draw.rect(screen, path_color, 
                        (screen_path_left, path_y, path_width, WINDOW_HEIGHT - path_y))
        
        # 走道纹理（土壤感）
        random.seed(50)
        for i in range(0, path_width, 10):
            for j in range(path_y, WINDOW_HEIGHT, 10):
                if random.random() > 0.6:
                    # 小石子/土块
                    stone_shade = random.randint(-20, 20)
                    stone_color = (200 + stone_shade, 170 + stone_shade, 120 + stone_shade)
                    stone_size = random.randint(2, 4)
                    pygame.draw.circle(screen, stone_color,
                                     (screen_path_left + i, j), stone_size)
        
        # 走道边缘（深棕色边界）
        edge_color = (120, 90, 60)
        pygame.draw.line(screen, edge_color, 
                        (screen_path_left, path_y), 
                        (screen_path_left, WINDOW_HEIGHT), 4)
        pygame.draw.line(screen, edge_color, 
                        (screen_path_left + path_width, path_y), 
                        (screen_path_left + path_width, WINDOW_HEIGHT), 4)
            

def draw_wedding_background(screen, camera_x):
    """绘制婚礼场景专用背景 - 蓝天白云"""
    
    # ========== 1. 绘制天空渐变（上浅下深的蓝色）==========
    for i in range(0, 500):  # 从顶部到地面
        # 从浅蓝 (135, 206, 250) 到深蓝 (100, 150, 255)
        ratio = i / 500
        
        r = int(135 - ratio * 35)
        g = int(206 - ratio * 56)
        b = int(250 + ratio * 5)
        
        sky_color = (r, g, b)
        pygame.draw.line(screen, sky_color, (0, i), (WINDOW_WIDTH, i))
    
    # ========== 2. 太阳（温暖的金色）==========
    sun_x = 850
    sun_y = 100
    
    # 太阳光晕（外圈）
    pygame.draw.circle(screen, (255, 240, 200), (sun_x, sun_y), 55)
    # 太阳主体（内圈）
    pygame.draw.circle(screen, (255, 223, 0), (sun_x, sun_y), 45)
    # 太阳核心（最亮）
    pygame.draw.circle(screen, (255, 255, 200), (sun_x, sun_y), 35)
    
    # ========== 3. 白云（视差滚动，移动慢）==========
    cloud_offset = camera_x * 0.2  # 云朵移动速度是摄像机的20%
    
    # 云朵数据：(x位置, y位置, 大小)
    clouds = [
        (150, 80, 1.0),
        (400, 120, 0.8),
        (700, 90, 1.2),
        (1000, 110, 0.9),
        (1300, 70, 1.1),
        (1600, 100, 1.0),
        (1900, 85, 0.85),
    ]
    
    for cloud_x, cloud_y, size in clouds:
        # 计算云朵在屏幕上的位置（带视差）
        screen_x = (cloud_x - int(cloud_offset)) % (SCENE_WIDTH + 300) - 150
        
        # 如果云朵在可见范围内
        if -200 < screen_x < WINDOW_WIDTH + 200:
            draw_cloud(screen, screen_x, cloud_y, size)
    
    # ========== 4. 远处的山脉剪影（可选，增加景深）==========
    mountain_offset = camera_x * 0.15  # 山脉移动更慢
    mountain_color = (100, 120, 150)  # 淡蓝灰色
    
    # 山脉轮廓点
    mountain_points = [
        (0, 450),
        (200 - int(mountain_offset) % 2000, 400),
        (400 - int(mountain_offset) % 2000, 380),
        (600 - int(mountain_offset) % 2000, 420),
        (800 - int(mountain_offset) % 2000, 390),
        (1000 - int(mountain_offset) % 2000, 430),
        (WINDOW_WIDTH, 450),
        (WINDOW_WIDTH, 500),
        (0, 500),
    ]
    
    # 绘制山脉
    pygame.draw.polygon(screen, mountain_color, mountain_points)


def draw_cloud(screen, x, y, size=1.0):
    """绘制单个白云"""
    # 云朵颜色（纯白到微灰）
    cloud_color = (255, 255, 255)
    cloud_shadow = (240, 240, 250)
    
    # 根据size调整云朵大小
    base_radius = int(25 * size)
    
    # 绘制云朵（多个圆形组成）
    # 主体圆（中间）
    pygame.draw.circle(screen, cloud_color, (int(x), int(y)), base_radius)
    
    # 左侧圆
    pygame.draw.circle(screen, cloud_color, 
                      (int(x - base_radius * 0.8), int(y + base_radius * 0.3)), 
                      int(base_radius * 0.8))
    
    # 右侧圆
    pygame.draw.circle(screen, cloud_color, 
                      (int(x + base_radius * 0.8), int(y + base_radius * 0.3)), 
                      int(base_radius * 0.8))
    
    # 上方圆（云朵顶部）
    pygame.draw.circle(screen, cloud_shadow, 
                      (int(x + base_radius * 0.3), int(y - base_radius * 0.5)), 
                      int(base_radius * 0.7))
    
    pygame.draw.circle(screen, cloud_color, 
                      (int(x - base_radius * 0.3), int(y - base_radius * 0.4)), 
                      int(base_radius * 0.6))
    


def draw_scene_title(screen, title, subtitle):
    """绘制场景标题"""
    font = pygame.font.Font(None, 48)
    
    # 标题
    title_text = font.render(title, True, WHITE)
    title_shadow = font.render(title, True, BLACK)
    screen.blit(title_shadow, (22, 22))
    screen.blit(title_text, (20, 20))
    
    # 副标题
    small_font = pygame.font.Font(None, 32)
    subtitle_text = small_font.render(subtitle, True, (255, 220, 0))
    subtitle_shadow = small_font.render(subtitle, True, BLACK)
    screen.blit(subtitle_shadow, (22, 72))
    screen.blit(subtitle_text, (20, 70))

def draw_game_over_dialog(screen):
    """绘制Game Over对话框"""
    # 半透明黑色背景
    overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT))
    overlay.set_alpha(200)
    overlay.fill(BLACK)
    screen.blit(overlay, (0, 0))
    
    # 对话框背景
    dialog_width = 500
    dialog_height = 300
    dialog_x = (WINDOW_WIDTH - dialog_width) // 2
    dialog_y = (WINDOW_HEIGHT - dialog_height) // 2
    
    pygame.draw.rect(screen, (40, 40, 40), 
                    (dialog_x, dialog_y, dialog_width, dialog_height))
    pygame.draw.rect(screen, RED, 
                    (dialog_x, dialog_y, dialog_width, dialog_height), 5)
    
    # Game Over文字
    font_large = pygame.font.Font(None, 72)
    game_over_text = font_large.render("GAME OVER", True, RED)
    text_rect = game_over_text.get_rect(center=(WINDOW_WIDTH//2, dialog_y + 80))
    screen.blit(game_over_text, text_rect)
    
    # 提示文字
    font_medium = pygame.font.Font(None, 36)
    hint_text = font_medium.render("You were defeated!", True, WHITE)
    hint_rect = hint_text.get_rect(center=(WINDOW_WIDTH//2, dialog_y + 140))
    screen.blit(hint_text, hint_rect)
    
    # 按钮
    button_font = pygame.font.Font(None, 40)
    
    # 重新开始按钮
    restart_text = button_font.render("RESTART (R)", True, WHITE)
    restart_bg = pygame.Rect(WINDOW_WIDTH//2 - 150, dialog_y + 190, 130, 50)
    pygame.draw.rect(screen, (0, 150, 0), restart_bg)
    pygame.draw.rect(screen, WHITE, restart_bg, 3)
    screen.blit(restart_text, (restart_bg.x + 10, restart_bg.y + 10))
    
    # 退出按钮
    quit_text = button_font.render("QUIT (Q)", True, WHITE)
    quit_bg = pygame.Rect(WINDOW_WIDTH//2 + 20, dialog_y + 190, 130, 50)
    pygame.draw.rect(screen, (150, 0, 0), quit_bg)
    pygame.draw.rect(screen, WHITE, quit_bg, 3)
    screen.blit(quit_text, (quit_bg.x + 10, quit_bg.y + 10))

def create_scene_1_thailand():
    """创建泰国场景数据"""
    platforms = [
        Platform(0, 500, SCENE_WIDTH, 100),
        Platform(300, 420, 150, 20),
        Platform(600, 350, 150, 20),
        Platform(900, 420, 150, 20),
        Platform(1200, 350, 150, 20),
        Platform(1500, 420, 150, 20),
        Platform(1750, 380, 200, 20),
    ]
    
    pits = [
        {'x': 500, 'y': 500, 'width': 120},
        {'x': 1350, 'y': 500, 'width': 150},
    ]
    
    crabs = [
        Crab(400, 452, 100),
        Crab(700, 452, 80),
        Crab(1300, 372, 50),
        Crab(675, 302, 50),
    ]
    
    background = load_background("assets/backgrounds/sence1.jpg", 
                                SCENE_WIDTH, WINDOW_HEIGHT)
    
    return {
        'name': 'THAILAND - BEACH',
        'name_cn': 'Scene 1 of 5',
        'platforms': platforms,
        'pits': pits,
        'enemies': crabs,
        'background': background
    }

def create_scene_2_tokyo():
    """创建东京场景数据"""
    platforms = [
        Platform(0, 500, SCENE_WIDTH, 100),
        Platform(300, 400, 150, 80),   # 日式房子（后续替换为JapaneseHouse）
        Platform(600, 350, 150, 100),
        Platform(900, 380, 130, 80),
        Platform(1200, 320, 160, 120),
        Platform(1600, 400, 140, 70),
    ]
    
    pits = [
        {'x': 800, 'y': 500, 'width': 100},
    ]
    
    ninjas = [
        Crab(350, 352, 50),  # 暂时用Crab，后续替换为Ninja
        Crab(650, 302, 60),
        Crab(950, 332, 50),
    ]
    
    background = load_background("assets/backgrounds/tokyo.jpg", 
                                SCENE_WIDTH, WINDOW_HEIGHT)
    
    return {
        'name': 'TOKYO - STREET',
        'name_cn': 'Scene 2 of 5',
        'platforms': platforms,
        'pits': pits,
        'enemies': ninjas,
        'background': background
    }
def create_scene_3_singapore():
    """创建新加坡场景数据 - 占位"""
    # TODO: 填充新加坡场景数据
    platforms = [Platform(0, 500, SCENE_WIDTH, 100)]
    pits = []
    enemies = []
    background = None  # 暂时用代码绘制背景
    
    return {
        'name': 'SINGAPORE - CITY',
        'name_cn': 'Scene 3 of 5',
        'platforms': platforms,
        'pits': pits,
        'enemies': enemies,
        'background': background
    }

def create_scene_4_canada():
    """创建加拿大场景数据 - 占位"""
    # TODO: 填充加拿大场景数据
    platforms = [Platform(0, 500, SCENE_WIDTH, 100)]
    pits = []
    enemies = []
    background = None
    
    return {
        'name': 'CANADA - SNOW',
        'name_cn': 'Scene 4 of 5',
        'platforms': platforms,
        'pits': pits,
        'enemies': enemies,
        'background': background
    }

def create_scene_5_china():
    """创建婚礼场景数据 - 短场景版（1200px）"""
    
    # ========== 婚礼场景专用宽度 ==========
    WEDDING_SCENE_WIDTH = 1200  # 比其他场景短（其他是2000）
    
    platforms = [
        Platform(0, 500, WEDDING_SCENE_WIDTH, 100),  # 使用短宽度
        Platform(200, 450, 200, 20),   # 左侧观礼台
        Platform(600, 450, 200, 20),   # 右侧观礼台
    ]
    
    pits = []
    
    # Guest重新布局（适配短场景）
    guests = [
        # 前排（地面，y=452）
        Guest(150, 452, 'blue'),
        Guest(220, 452, 'pink'),
        Guest(350, 452, 'green'),
        Guest(420, 452, 'blue'),
        Guest(700, 452, 'pink'),
        Guest(770, 452, 'green'),
        
        # 后排（台阶上，y=402）
        Guest(250, 402, 'blue'),
        Guest(380, 402, 'pink'),
        Guest(650, 402, 'green'),
        Guest(750, 402, 'blue'),
    ]
    
    # 装饰花朵（适配短场景，12朵）
    flowers = [
        Flower(100, 480, 'rose'),
        Flower(130, 490, 'tulip'),
        Flower(180, 485, 'rose'),
        Flower(300, 478, 'sunflower'),
        Flower(350, 492, 'tulip'),
        Flower(500, 482, 'rose'),
        Flower(550, 488, 'rose'),
        Flower(850, 480, 'rose'),
        Flower(900, 485, 'tulip'),
        Flower(950, 478, 'rose'),
        Flower(1000, 490, 'rose'),
        Flower(1050, 488, 'sunflower'),
    ]
    
    # 新娘在最右边（面朝左）- 位置适配短场景
    bride = Bride(1100, 428)  # 从1900改到1100
    
    background = load_background("assets/backgrounds/wedding.jpg", 
                                WEDDING_SCENE_WIDTH, WINDOW_HEIGHT)  # 使用短宽度
    
    return {
        'name': 'WEDDING - GARDEN',
        'name_cn': 'Scene 5 of 5 - Final',
        'platforms': platforms,
        'pits': pits,
        'enemies': guests,
        'background': background,
        'bride': bride,
        'flowers': flowers,
        'is_wedding': True,
        'scene_width': WEDDING_SCENE_WIDTH,  # ← 关键：存储场景宽度
    }

def load_all_scenes():
    """加载所有场景配置"""
    print("=" * 50)
    print("正在加载场景...")
    
    scenes = {
        1: create_scene_1_thailand(),
        2: create_scene_2_tokyo(),
        3: create_scene_3_singapore(),
        4: create_scene_4_canada(),
        5: create_scene_5_china()
    }
    
    print(f"✅ 成功加载 {len(scenes)} 个场景")
    print("=" * 50)
    
    return scenes

def main():
    screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    pygame.display.set_caption("5场景游戏")
    clock = pygame.time.Clock()
    
    # ========== 加载所有场景 ==========
    scenes = load_all_scenes()
    current_scene = 1  # 从第1关开始
    
    # ========== 获取当前场景数据 ==========
    scene_data = scenes[current_scene]
    platforms = scene_data['platforms']
    pits = scene_data['pits']
    enemies = scene_data['enemies']
    background_img = scene_data['background']
    bride = scene_data.get('bride', None)  # 获取新娘（如果有）
    is_wedding_scene = scene_data.get('is_wedding', False)
    current_scene_width = scene_data.get('scene_width', SCENE_WIDTH)
    
    # 创建游戏对象
    camera = Camera()
    player = Player(100, 400)
    
    running = True
    game_over = False

    dialogue_active = False
    
    while running:
        # 事件处理
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            
            if event.type == pygame.KEYDOWN:
                if dialogue_active:
                    # ========== 对话框激活时 ==========
                    if event.key == pygame.K_ESCAPE:
                        dialogue_active = False  

                elif game_over:
                    if event.key == pygame.K_r:
                        # 重新开始当前场景
                        player.x = 100
                        player.y = 400
                        player.vel_y = 0
                        player.alive = True
                        game_over = False
                    elif event.key == pygame.K_q:
                        running = False
                else:
                    if event.key == pygame.K_SPACE and player.on_ground:
                        player.vel_y = -16
                    if event.key == pygame.K_RETURN:
                        if is_wedding_scene and bride and bride.is_near(player.x):
                            dialogue_active = True
        
        if not game_over and not dialogue_active:
            # 更新
            keys = pygame.key.get_pressed()
            if keys[pygame.K_LEFT] or keys[pygame.K_a]:
                player.x -= player.speed
            if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
                player.x += player.speed
                if not is_wedding_scene:
                    if player.x > SCENE_WIDTH - player.width:
                        player.x = SCENE_WIDTH - player.width
                elif is_wedding_scene:
                    max_x = current_scene_width - player.width - 100
                    if player.x > max_x:
                        player.x = max_x

            player.update(platforms, pits)
            
            for enemy in enemies:
                if hasattr(enemy, 'update'):  # Guest没有update方法
                    enemy.update()
            
            camera.update(player)
            
            # 碰撞检测
            if player.alive and not is_wedding_scene:
                for enemy in enemies:
                    if (player.x < enemy.x + enemy.width and
                        player.x + player.width > enemy.x and
                        player.y < enemy.y + enemy.height and
                        player.y + player.height > enemy.y):
                        player.alive = False
                        game_over = True
            
            if not player.alive:
                game_over = True
            
            # ========== 场景切换检测 ==========
            if player.x >= current_scene_width - 100 and current_scene < TOTAL_SCENES:
                print(f"✅ 通过场景 {current_scene}！")
                current_scene += 1
                
                # 加载下一场景数据
                scene_data = scenes[current_scene]
                platforms = scene_data['platforms']
                pits = scene_data['pits']
                enemies = scene_data['enemies']
                background_img = scene_data['background']

                # ========== 新增：更新婚礼场景数据 ==========
                bride = scene_data.get('bride', None)
                is_wedding_scene = scene_data.get('is_wedding', False)
                current_scene_width = scene_data.get('scene_width', SCENE_WIDTH) 
                # =========================================
                
                # 重置玩家位置
                player.x = 50
                player.y = 400
                player.vel_y = 0
                camera.x = 0
                
                print(f"🎮 进入场景 {current_scene}: {scene_data['name']}")
            
            # ========== 游戏通关检测 ==========
            if current_scene == TOTAL_SCENES and player.x >= SCENE_WIDTH - 100:
                print("🎉🎉🎉 恭喜通关！🎉🎉🎉")
                # TODO: 显示通关画面
        
        # 绘制
        if is_wedding_scene:
            # 婚礼场景：蓝天白云背景
            draw_wedding_background(screen, camera.x)
        else:
            # 其他场景：图片背景或代码背景
            draw_background(screen, camera.x, background_img)
        
        # 地面层
        if is_wedding_scene:
            # 婚礼场景：绿色草坪
            draw_wedding_ground(screen, camera.x)
        else:
            # 其他场景：沙滩
            draw_ground(screen, camera.x)
        
        for platform in platforms:
            if is_wedding_scene and platform.y >= 500 and platform.height >= 100:
                continue  # 让草坪显示出来
            platform.draw(screen, camera.x)

        # ========== 新增：绘制花朵 ==========
        if is_wedding_scene and 'flowers' in scene_data:
            for flower in scene_data['flowers']:
                flower.draw(screen, camera.x)
        # ===================================
        
        for enemy in enemies:
            enemy.draw_pixel_art(screen, camera.x)

        if bride:
            bride.draw_pixel_art(screen, camera.x)

            if bride.is_near(player.x) and not dialogue_active:
                hint_font = pygame.font.Font(None, 28)
                hint = hint_font.render("Press ENTER to talk", True, (255, 255, 255))
                hint_shadow = hint_font.render("Press ENTER to talk", True, (0, 0, 0))
                screen.blit(hint_shadow, (WINDOW_WIDTH // 2 - 102, WINDOW_HEIGHT - 102))
                screen.blit(hint, (WINDOW_WIDTH // 2 - 100, WINDOW_HEIGHT - 100))
        
        if player.alive:
            player.draw_pixel_art(screen, camera.x)

        draw_pits(screen, camera.x, pits)
        
        # UI - 使用当前场景信息
        draw_scene_title(screen, scene_data['name'], scene_data['name_cn'])
        
        font = pygame.font.Font(None, 28)
        pos_text = font.render(f"Position: {int(player.x)}/{SCENE_WIDTH}", True, (255, 255, 255))
        screen.blit(pos_text, (WINDOW_WIDTH - 250, 20))
        
        # 场景进度
        scene_text = font.render(f"Scene {current_scene}/{TOTAL_SCENES}", True, (255, 220, 0))
        screen.blit(scene_text, (WINDOW_WIDTH - 250, 50))

        if dialogue_active:
            dialogue_lines = [
                "Hello, my love!",
                "Thank you for coming all this way.",
                "Our journey together has just begun...",
            ]
            draw_dialogue_box(screen, dialogue_lines)
        
        if game_over:
            draw_game_over_dialog(screen)
        
        pygame.display.flip()
        clock.tick(FPS)
    
    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
