import pygame
import sys
import os

pygame.init()

# 游戏设置
WINDOW_WIDTH = 1000
WINDOW_HEIGHT = 600
FPS = 60

# 颜色定义
SKY_BLUE = (92, 148, 252)
GROUND_BROWN = (139, 69, 19)
BLOCK_COLOR = (210, 105, 30)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
COIN_COLOR = (255, 215, 0)

# 角色颜色（用于代码绘制模式）
SKIN = (255, 220, 177)
HAIR_BROWN = (101, 67, 33)
HAIR_BLONDE = (255, 220, 100)
DRESS_PINK = (255, 182, 193)
DRESS_DARK = (255, 120, 150)
SHIRT_BLUE = (65, 105, 225)
PANTS_BROWN = (139, 90, 43)
CROWN_GOLD = (255, 215, 0)
RED = (255, 0, 0)

# ========================================
# 美术模式设置 - 在这里切换！
# ========================================
USE_SPRITE_IMAGES = False  # False=代码绘制, True=使用图片

# 图片文件路径（如果使用图片模式）
ASSETS_PATH = "assets/"  # 图片文件夹
HERO_IMAGE = "hero.png"
PRINCESS_IMAGE = "princess.png"
ENEMY_IMAGE = "enemy.png"

class Player:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.width = 64
        self.height = 64
        self.vel_y = 0
        self.vel_x = 0
        self.jumping = False
        self.on_ground = False
        self.facing_right = True
        
        # 如果使用图片模式，加载图片
        if USE_SPRITE_IMAGES:
            try:
                img_path = os.path.join(ASSETS_PATH, HERO_IMAGE)
                original = pygame.image.load(img_path).convert_alpha()
                self.image = pygame.transform.scale(original, (self.width, self.height))
                self.image_flipped = pygame.transform.flip(self.image, True, False)
            except:
                print(f"警告：无法加载 {img_path}，使用代码绘制模式")
                self.image = None
        else:
            self.image = None
    
    def draw_code(self, screen):
        """代码绘制模式"""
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
        
        for row in range(16):
            for col in range(16):
                if hero[row][col] != 0:
                    draw_col = 15 - col if not self.facing_right else col
                    color = colors[hero[row][col]]
                    pygame.draw.rect(screen, color,
                                   (self.x + draw_col * pixel_size,
                                    self.y + row * pixel_size,
                                    pixel_size, pixel_size))
    
    def draw(self, screen):
        """绘制角色（自动选择模式）"""
        if USE_SPRITE_IMAGES and self.image:
            # 图片模式
            img = self.image_flipped if not self.facing_right else self.image
            screen.blit(img, (self.x, self.y))
        else:
            # 代码绘制模式
            self.draw_code(screen)
    
    def update(self, platforms):
        # 重力
        self.vel_y += 0.8
        if self.vel_y > 15:
            self.vel_y = 15
        
        # 移动
        self.x += self.vel_x
        self.y += self.vel_y
        
        # 边界检测
        if self.x < 0:
            self.x = 0
        if self.x > WINDOW_WIDTH - self.width:
            self.x = WINDOW_WIDTH - self.width
        
        # 碰撞检测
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

class Princess:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.width = 64
        self.height = 64
        self.animation_frame = 0
        
        # 如果使用图片模式，加载图片
        if USE_SPRITE_IMAGES:
            try:
                img_path = os.path.join(ASSETS_PATH, PRINCESS_IMAGE)
                original = pygame.image.load(img_path).convert_alpha()
                self.image = pygame.transform.scale(original, (self.width, self.height))
            except:
                print(f"警告：无法加载 {img_path}，使用代码绘制模式")
                self.image = None
        else:
            self.image = None
    
    def draw_code(self, screen):
        """代码绘制模式"""
        pixel_size = 4
        
        princess = [
            [0,0,0,6,6,6,6,6,6,6,6,0,0,0,0,0],
            [0,0,0,6,7,6,7,6,7,6,7,6,0,0,0,0],
            [0,0,2,2,2,2,2,2,2,2,2,2,2,0,0,0],
            [0,2,2,2,2,2,2,2,2,2,2,2,2,2,0,0],
            [0,2,1,1,1,5,1,1,1,5,1,1,1,2,0,0],
            [0,2,1,1,1,5,1,1,1,5,1,1,1,2,0,0],
            [0,0,1,1,1,1,1,1,1,1,1,1,1,0,0,0],
            [0,0,1,1,1,9,9,9,9,9,1,1,1,0,0,0],
            [0,0,0,3,3,3,3,3,3,3,3,3,0,0,0,0],
            [0,0,3,3,4,3,3,3,3,3,4,3,3,0,0,0],
            [0,3,3,4,4,3,3,3,3,3,4,4,3,3,0,0],
            [0,3,3,3,3,3,8,3,3,8,3,3,3,3,0,0],
            [3,3,3,3,3,8,8,3,3,8,8,3,3,3,3,0],
            [0,3,3,3,3,3,3,3,3,3,3,3,3,3,0,0],
            [0,0,3,3,3,3,0,0,0,0,3,3,3,3,0,0],
            [0,0,0,4,4,0,0,0,0,0,0,4,4,0,0,0],
        ]
        
        colors = {
            1: SKIN, 2: HAIR_BLONDE, 3: DRESS_PINK, 4: DRESS_DARK,
            5: (100, 149, 237), 6: CROWN_GOLD, 7: RED,
            8: WHITE, 9: (255, 182, 193)
        }
        
        for row in range(16):
            for col in range(16):
                if princess[row][col] != 0:
                    color = colors[princess[row][col]]
                    pygame.draw.rect(screen, color,
                                   (self.x + col * pixel_size,
                                    self.y + row * pixel_size,
                                    pixel_size, pixel_size))
    
    def draw(self, screen):
        """绘制公主（自动选择模式）"""
        if USE_SPRITE_IMAGES and self.image:
            # 图片模式
            screen.blit(self.image, (self.x, self.y))
        else:
            # 代码绘制模式
            self.draw_code(screen)
        
        # 绘制爱心特效（两种模式都显示）
        self.animation_frame += 0.1
        heart_offset = abs(5 * pygame.math.Vector2(self.animation_frame, 0).rotate(self.animation_frame * 50).y)
        self.draw_heart(screen, self.x + 20, int(self.y - 20 + heart_offset))
    
    def draw_heart(self, screen, x, y):
        """绘制爱心"""
        heart = [
            [0,1,1,0,1,1,0],
            [1,2,2,1,2,2,1],
            [1,2,2,2,2,2,1],
            [0,1,2,2,2,1,0],
            [0,0,1,2,1,0,0],
            [0,0,0,1,0,0,0],
        ]
        
        pixel_size = 2
        for row in range(6):
            for col in range(7):
                if heart[row][col] == 1:
                    pygame.draw.rect(screen, (255, 0, 100),
                                   (x + col * pixel_size, y + row * pixel_size,
                                    pixel_size, pixel_size))
                elif heart[row][col] == 2:
                    pygame.draw.rect(screen, (255, 100, 150),
                                   (x + col * pixel_size, y + row * pixel_size,
                                    pixel_size, pixel_size))

class Enemy:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.width = 48
        self.height = 48
        self.vel_x = 1.5
        
        # 如果使用图片模式，加载图片
        if USE_SPRITE_IMAGES:
            try:
                img_path = os.path.join(ASSETS_PATH, ENEMY_IMAGE)
                original = pygame.image.load(img_path).convert_alpha()
                self.image = pygame.transform.scale(original, (self.width, self.height))
            except:
                print(f"警告：无法加载 {img_path}，使用代码绘制模式")
                self.image = None
        else:
            self.image = None
    
    def draw_code(self, screen):
        """代码绘制模式"""
        pixel_size = 3
        
        goomba = [
            [0,0,0,0,1,1,1,1,1,1,1,1,0,0,0,0],
            [0,0,0,1,1,3,1,1,1,1,3,1,1,0,0,0],
            [0,0,1,1,1,1,1,1,1,1,1,1,1,1,0,0],
            [0,1,1,2,2,2,1,1,1,1,2,2,2,1,1,0],
            [1,1,2,2,2,2,2,1,1,2,2,2,2,2,1,1],
            [1,1,2,2,2,2,2,1,1,2,2,2,2,2,1,1],
            [1,1,1,2,2,2,1,1,1,1,2,2,2,1,1,1],
            [0,1,1,1,1,1,1,1,1,1,1,1,1,1,1,0],
            [0,1,1,4,4,4,1,1,1,1,4,4,4,1,1,0],
            [0,1,1,4,5,4,1,1,1,1,4,5,4,1,1,0],
            [0,0,1,1,4,1,1,1,1,1,1,4,1,1,0,0],
            [0,0,1,1,1,1,1,6,6,1,1,1,1,1,0,0],
            [0,0,1,1,1,1,6,6,6,6,1,1,1,1,0,0],
            [0,0,0,1,1,1,1,1,1,1,1,1,1,0,0,0],
            [0,0,0,1,1,1,0,0,0,0,1,1,1,0,0,0],
            [0,0,1,1,1,0,0,0,0,0,0,1,1,1,0,0],
        ]
        
        colors = {
            1: (139, 69, 19), 2: (210, 180, 140), 3: WHITE,
            4: WHITE, 5: BLACK, 6: (90, 40, 10)
        }
        
        for row in range(16):
            for col in range(16):
                if goomba[row][col] != 0:
                    color = colors[goomba[row][col]]
                    pygame.draw.rect(screen, color,
                                   (self.x + col * pixel_size,
                                    self.y + row * pixel_size,
                                    pixel_size, pixel_size))
    
    def draw(self, screen):
        """绘制敌人（自动选择模式）"""
        if USE_SPRITE_IMAGES and self.image:
            # 图片模式
            screen.blit(self.image, (self.x, self.y))
        else:
            # 代码绘制模式
            self.draw_code(screen)
    
    def update(self):
        self.x += self.vel_x
        if self.x > WINDOW_WIDTH - 100 or self.x < 50:
            self.vel_x *= -1

class Platform:
    def __init__(self, x, y, width, height):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
    
    def draw(self, screen):
        brick_size = 16
        for i in range(0, self.width, brick_size):
            for j in range(0, self.height, brick_size):
                pygame.draw.rect(screen, BLOCK_COLOR,
                               (self.x + i, self.y + j, brick_size, brick_size))
                pygame.draw.rect(screen, (165, 85, 30),
                               (self.x + i, self.y + j, brick_size, brick_size), 2)

class Coin:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.collected = False
        self.animation = 0
    
    def draw(self, screen):
        if not self.collected:
            self.animation += 0.2
            offset = abs(3 * pygame.math.Vector2(self.animation, 0).rotate(self.animation * 40).y)
            
            coin_art = [
                [0,1,1,1,0],
                [1,1,2,1,1],
                [1,2,2,2,1],
                [1,1,2,1,1],
                [0,1,1,1,0],
            ]
            
            pixel_size = 3
            for row in range(5):
                for col in range(5):
                    if coin_art[row][col] == 1:
                        pygame.draw.rect(screen, COIN_COLOR,
                                       (self.x + col * pixel_size,
                                        self.y - int(offset) + row * pixel_size,
                                        pixel_size, pixel_size))
                    elif coin_art[row][col] == 2:
                        pygame.draw.rect(screen, (255, 255, 150),
                                       (self.x + col * pixel_size,
                                        self.y - int(offset) + row * pixel_size,
                                        pixel_size, pixel_size))

def main():
    screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    
    # 显示当前模式
    mode_text = "图片模式" if USE_SPRITE_IMAGES else "代码绘制模式"
    pygame.display.set_caption(f"像素游戏 - {mode_text}")
    
    clock = pygame.time.Clock()
    
    # 创建游戏对象
    player = Player(50, 400)
    princess = Princess(900, 380)
    
    platforms = [
        Platform(0, 500, WINDOW_WIDTH, 100),
        Platform(200, 420, 120, 20),
        Platform(400, 350, 120, 20),
        Platform(650, 420, 120, 20),
    ]
    
    enemies = [
        Enemy(300, 372),
        Enemy(550, 302),
    ]
    
    coins = [
        Coin(230, 380),
        Coin(430, 310),
        Coin(680, 380),
    ]
    
    font = pygame.font.Font(None, 48)
    small_font = pygame.font.Font(None, 28)
    
    game_won = False
    score = 0
    
    # 显示启动提示
    print("="*50)
    print(f"当前美术模式: {mode_text}")
    if USE_SPRITE_IMAGES:
        print(f"图片路径: {ASSETS_PATH}")
        print("提示：如果图片加载失败，会自动切换到代码绘制模式")
    else:
        print("提示：想使用图片？在代码中将 USE_SPRITE_IMAGES 改为 True")
    print("="*50)
    
    running = True
    while running:
        clock.tick(FPS)
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE and player.on_ground:
                    player.vel_y = -16
                    player.jumping = True
                if event.key == pygame.K_r and game_won:
                    player.x = 50
                    player.y = 400
                    game_won = False
                    for coin in coins:
                        coin.collected = False
                    score = 0
        
        keys = pygame.key.get_pressed()
        player.vel_x = 0
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            player.vel_x = -5
            player.facing_right = False
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            player.vel_x = 5
            player.facing_right = True
        
        # 更新
        if not game_won:
            player.update(platforms)
            for enemy in enemies:
                enemy.update()
            
            for coin in coins:
                if not coin.collected:
                    if (abs(player.x - coin.x) < 40 and
                        abs(player.y - coin.y) < 40):
                        coin.collected = True
                        score += 10
            
            if abs(player.x - princess.x) < 60:
                game_won = True
            
            if player.y > WINDOW_HEIGHT:
                player.x = 50
                player.y = 400
                player.vel_y = 0
        
        # 绘制
        screen.fill(SKY_BLUE)
        
        # 云朵
        for i in range(3):
            x = 150 + i * 350
            y = 60 + i * 30
            for j in range(3):
                pygame.draw.circle(screen, WHITE, (x + j * 20, y), 15)
        
        for platform in platforms:
            platform.draw(screen)
        
        # 陷阱标记
        pygame.draw.rect(screen, BLACK, (350, 500, 100, 10))
        pygame.draw.line(screen, BLACK, (350, 510), (400, 550), 3)
        pygame.draw.line(screen, BLACK, (450, 510), (400, 550), 3)
        
        for coin in coins:
            coin.draw(screen)
        
        for enemy in enemies:
            enemy.draw(screen)
        
        player.draw(screen)
        princess.draw(screen)
        
        # UI
        score_text = small_font.render(f"Score: {score}", True, BLACK)
        screen.blit(score_text, (10, 10))
        
        controls_text = small_font.render("← → / A D: 移动  |  空格: 跳跃", True, BLACK)
        screen.blit(controls_text, (10, 40))
        
        mode_display = small_font.render(f"模式: {mode_text}", True, BLACK)
        screen.blit(mode_display, (10, 70))
        
        # 胜利画面
        if game_won:
            overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT))
            overlay.set_alpha(220)
            overlay.fill((0, 0, 0))
            screen.blit(overlay, (0, 0))
            
            win_text1 = font.render("✨ 恭喜通关! ✨", True, COIN_COLOR)
            win_text2 = font.render("送给我最爱的妻子", True, DRESS_PINK)
            restart_text = small_font.render("按 R 重新开始", True, WHITE)
            
            screen.blit(win_text1, (WINDOW_WIDTH//2 - 150, WINDOW_HEIGHT//2 - 60))
            screen.blit(win_text2, (WINDOW_WIDTH//2 - 180, WINDOW_HEIGHT//2))
            screen.blit(restart_text, (WINDOW_WIDTH//2 - 100, WINDOW_HEIGHT//2 + 60))
        
        pygame.display.flip()
    
    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
