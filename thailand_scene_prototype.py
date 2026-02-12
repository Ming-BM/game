import pygame
import sys

pygame.init()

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

def draw_background(screen, camera_x):
    """绘制泰国海滩背景"""
    # 天空
    screen.fill(SKY_BLUE)
    
    # 太阳
    pygame.draw.circle(screen, SUN_COLOR, (850, 80), 50)
    pygame.draw.circle(screen, (255, 255, 200), (850, 80), 45)
    
    # 云朵（远景，不随摄像机移动太多）
    cloud_offset = camera_x * 0.3
    for i in range(5):
        x = 200 + i * 400 - int(cloud_offset) % 2000
        y = 80 + (i % 2) * 40
        for j in range(3):
            pygame.draw.circle(screen, WHITE, (int(x + j * 25), y), 20)
    
    # 远处的海洋（视差效果）
    ocean_offset = camera_x * 0.5
    ocean_y = 400
    for i in range(-200, WINDOW_WIDTH + 200, 100):
        x = i - int(ocean_offset) % 100
        # 波浪
        pygame.draw.arc(screen, OCEAN_BLUE, 
                       (x, ocean_y, 100, 50), 0, 3.14, 3)
    
    # 棕榈树（远景）
    tree_offset = camera_x * 0.6
    for i in range(3):
        tree_x = 300 + i * 600 - int(tree_offset) % 1800
        if -100 < tree_x < WINDOW_WIDTH + 100:
            # 树干
            pygame.draw.rect(screen, PALM_BROWN, (tree_x, 350, 20, 100))
            # 叶子
            for j in range(5):
                angle = j * 72
                end_x = tree_x + 10 + 50 * pygame.math.Vector2(1, 0).rotate(angle).x
                end_y = 350 + 50 * pygame.math.Vector2(1, 0).rotate(angle).y
                pygame.draw.line(screen, PALM_GREEN, 
                               (tree_x + 10, 350), (end_x, end_y), 8)
                # 叶片
                pygame.draw.circle(screen, PALM_GREEN, (int(end_x), int(end_y)), 15)

def draw_ground(screen, camera_x):
    """绘制沙滩地面"""
    ground_y = 500
    
    # 沙滩主体
    pygame.draw.rect(screen, SAND_COLOR, (0, ground_y, WINDOW_WIDTH, WINDOW_HEIGHT - ground_y))
    
    # 沙滩纹理（一些小点）
    for i in range(0, SCENE_WIDTH, 50):
        x = (i - int(camera_x)) % WINDOW_WIDTH
        for j in range(ground_y, WINDOW_HEIGHT, 30):
            if (i + j) % 5 == 0:
                pygame.draw.circle(screen, SAND_DARK, (x, j), 2)

def draw_scene_title(screen):
    """绘制场景标题 - 像素风格"""
    # 使用默认字体（支持中文）
    try:
        font = pygame.font.Font(None, 48)
        # 如果系统支持中文字体
        title_text = "Thailand - Beach"
    except:
        font = pygame.font.Font(None, 48)
        title_text = "Thailand"
    
    # 创建像素化效果的文字
    text_surface = font.render(title_text, True, WHITE)
    text_shadow = font.render(title_text, True, BLACK)
    
    # 阴影
    screen.blit(text_shadow, (22, 22))
    # 主文字
    screen.blit(text_surface, (20, 20))
    
    # 添加中文（使用系统中文字体）
    try:
        cn_font = pygame.font.SysFont('microsoftyahei,simsun,simhei', 36)
        cn_text = cn_font.render("泰国", True, (255, 220, 0))
        cn_shadow = cn_font.render("泰国", True, BLACK)
        screen.blit(cn_shadow, (22, 72))
        screen.blit(cn_text, (20, 70))
    except:
        pass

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
    try:
        cn_font = pygame.font.SysFont('microsoftyahei,simsun,simhei', 32)
        hint_text = cn_font.render("游戏结束", True, WHITE)
        hint_rect = hint_text.get_rect(center=(WINDOW_WIDTH//2, dialog_y + 140))
        screen.blit(hint_text, hint_rect)
    except:
        pass
    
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

def main():
    screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    pygame.display.set_caption("泰国海滩场景 - Scene 1 原型")
    clock = pygame.time.Clock()
    
    # 创建摄像机
    camera = Camera()
    
    # 创建玩家
    player = Player(100, 400)
    
    # 创建平台（场景宽度2000，比原来多）
    platforms = [
        Platform(0, 500, SCENE_WIDTH, 100),  # 地面
        Platform(300, 420, 150, 20),   # 浮空平台1
        Platform(600, 350, 150, 20),   # 浮空平台2
        Platform(900, 420, 150, 20),   # 浮空平台3
        Platform(1200, 350, 150, 20),  # 浮空平台4
        Platform(1500, 420, 150, 20),  # 浮空平台5
        Platform(1750, 380, 200, 20),  # 终点平台
    ]
    
    # 创建陷阱（坑）
    pits = [
        {'x': 500, 'y': 500, 'width': 120},
        {'x': 1350, 'y': 500, 'width': 150},
    ]
    
    # 创建螃蟹敌人
    crabs = [
        Crab(400, 452, 100),   # 平台上的螃蟹
        Crab(700, 452, 80),
        Crab(1000, 452, 100),
        Crab(1300, 382, 80),
        Crab(1600, 452, 100),
    ]
    
    font = pygame.font.Font(None, 32)
    game_over = False
    
    print("="*60)
    print("泰国场景原型 - 操作说明:")
    print("方向键 ← → 或 A D: 移动")
    print("空格: 跳跃")
    print("Game Over后: R=重新开始, Q=退出")
    print("="*60)
    
    running = True
    while running:
        clock.tick(FPS)
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            
            if event.type == pygame.KEYDOWN:
                # 游戏中的控制
                if not game_over:
                    if event.key == pygame.K_SPACE and player.on_ground and player.alive:
                        player.vel_y = -16
                        player.jumping = True
                
                # Game Over状态的控制
                if game_over:
                    if event.key == pygame.K_r:
                        # 重新开始
                        player = Player(100, 400)
                        game_over = False
                        camera.x = 0
                    elif event.key == pygame.K_q:
                        running = False
        
        # 游戏进行中的更新
        if not game_over:
            keys = pygame.key.get_pressed()
            player.vel_x = 0
            if keys[pygame.K_LEFT] or keys[pygame.K_a]:
                player.vel_x = -5
                player.facing_right = False
            if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
                player.vel_x = 5
                player.facing_right = True
            
            # 更新玩家
            player.update(platforms, pits)
            
            # 更新摄像机
            camera.update(player)
            
            # 更新螃蟹
            for crab in crabs:
                crab.update()
                # 检测碰撞
                if crab.check_collision(player):
                    player.alive = False
            
            # 检测玩家是否死亡
            if not player.alive:
                game_over = True
        
        # 绘制
        # 背景
        draw_background(screen, camera.x)
        
        # 地面
        draw_ground(screen, camera.x)
        
        # 陷阱标记
        for pit in pits:
            screen_x = pit['x'] - camera.x
            if -100 < screen_x < WINDOW_WIDTH + 100:
                # 绘制陷阱标志
                pygame.draw.rect(screen, BLACK, (screen_x, pit['y'], pit['width'], 10))
                pygame.draw.line(screen, BLACK, 
                               (screen_x, pit['y'] + 10), 
                               (screen_x + pit['width']//2, pit['y'] + 50), 3)
                pygame.draw.line(screen, BLACK, 
                               (screen_x + pit['width'], pit['y'] + 10), 
                               (screen_x + pit['width']//2, pit['y'] + 50), 3)
        
        # 平台
        for platform in platforms:
            if platform.y < 500:  # 不绘制地面平台，已经在draw_ground中处理
                platform.draw(screen, camera.x)
        
        # 螃蟹
        for crab in crabs:
            screen_x = crab.x - camera.x
            if -100 < screen_x < WINDOW_WIDTH + 100:
                crab.draw_pixel_art(screen, camera.x)
        
        # 玩家
        player.draw_pixel_art(screen, camera.x)
        
        # UI
        draw_scene_title(screen)
        
        # 进度提示
        progress_text = font.render(f"Position: {int(player.x)}/{SCENE_WIDTH}", True, WHITE)
        progress_shadow = font.render(f"Position: {int(player.x)}/{SCENE_WIDTH}", True, BLACK)
        screen.blit(progress_shadow, (WINDOW_WIDTH - 282, 22))
        screen.blit(progress_text, (WINDOW_WIDTH - 280, 20))
        
        # Game Over对话框
        if game_over:
            draw_game_over_dialog(screen)
        
        pygame.display.flip()
    
    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
