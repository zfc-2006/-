import pygame
import random
import math
from enum import Enum

# 初始化Pygame
pygame.init()

# 游戏常数
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
FPS = 60
GAME_DURATION = 30  # 游戏时长（秒）

# 颜色定义
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GREEN = (0, 200, 0)
RED = (255, 0, 0)
BROWN = (139, 69, 19)
DARK_GREEN = (34, 139, 34)

class MoleState(Enum):
    """地鼠状态"""
    HIDING = 0
    APPEARING = 1
    VISIBLE = 2
    DISAPPEARING = 3

class Mole:
    """地鼠类"""
    def __init__(self, x, y, hole_radius=40):
        self.x = x
        self.y = y
        self.hole_radius = hole_radius
        self.mole_radius = 25
        self.state = MoleState.HIDING
        self.visible_progress = 0  # 0-1，用于动画
        self.state_timer = 0
        self.hide_duration = random.randint(100, 300)  # 隐藏时长
        self.visible_duration = random.randint(100, 200)  # 显示时长
        self.is_hit = False
    
    def update(self):
        """更新地鼠状态"""
        self.state_timer += 1
        
        if self.state == MoleState.HIDING:
            if self.state_timer >= self.hide_duration:
                self.state = MoleState.APPEARING
                self.state_timer = 0
        
        elif self.state == MoleState.APPEARING:
            self.visible_progress = min(self.state_timer / 10, 1.0)
            if self.visible_progress >= 1.0:
                self.state = MoleState.VISIBLE
                self.state_timer = 0
                self.is_hit = False
        
        elif self.state == MoleState.VISIBLE:
            if self.state_timer >= self.visible_duration or self.is_hit:
                self.state = MoleState.DISAPPEARING
                self.state_timer = 0
        
        elif self.state == MoleState.DISAPPEARING:
            self.visible_progress = max(1.0 - self.state_timer / 10, 0.0)
            if self.visible_progress <= 0:
                self.state = MoleState.HIDING
                self.state_timer = 0
                self.hide_duration = random.randint(100, 300)
                self.visible_duration = random.randint(100, 200)
    
    def draw(self, screen):
        """绘制地鼠"""
        # 绘制洞
        pygame.draw.circle(screen, BLACK, (int(self.x), int(self.y)), self.hole_radius)
        pygame.draw.circle(screen, (50, 50, 50), (int(self.x), int(self.y)), self.hole_radius - 3)
        
        # 根据状态绘制地鼠
        if self.state != MoleState.HIDING:
            current_radius = int(self.mole_radius * self.visible_progress)
            
            if current_radius > 0:
                # 身体
                pygame.draw.circle(screen, BROWN, (int(self.x), int(self.y) - int(10 * self.visible_progress)), current_radius)
                
                # 眼睛
                eye_offset = int(10 * self.visible_progress)
                eye_y = int(self.y) - int(15 * self.visible_progress)
                pygame.draw.circle(screen, BLACK, (int(self.x) - eye_offset, eye_y), 3)
                pygame.draw.circle(screen, BLACK, (int(self.x) + eye_offset, eye_y), 3)
                
                # 鼻子
                pygame.draw.circle(screen, RED, (int(self.x), int(self.y) - int(5 * self.visible_progress)), 2)
    
    def is_clicked(self, mouse_x, mouse_y):
        """检查是否被点击"""
        if self.state in [MoleState.VISIBLE, MoleState.DISAPPEARING, MoleState.APPEARING]:
            distance = math.sqrt((mouse_x - self.x) ** 2 + (mouse_y - self.y) ** 2)
            if distance <= self.mole_radius * self.visible_progress:
                self.is_hit = True
                return True
        return False

class Game:
    """游戏主类"""
    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("打地鼠 - Whack a Mole!")
        self.clock = pygame.time.Clock()
        self.font_large = pygame.font.Font(None, 72)
        self.font_medium = pygame.font.Font(None, 48)
        self.font_small = pygame.font.Font(None, 36)
        
        self.reset_game()
    
    def reset_game(self):
        """重置游戏"""
        self.score = 0
        self.time_remaining = GAME_DURATION
        self.game_over = False
        self.start_ticks = pygame.time.get_ticks()
        
        # 创建地鼠
        self.moles = []
        rows, cols = 3, 3
        spacing_x = SCREEN_WIDTH // (cols + 1)
        spacing_y = (SCREEN_HEIGHT - 100) // (rows + 1)
        
        for i in range(rows):
            for j in range(cols):
                x = spacing_x * (j + 1)
                y = spacing_y * (i + 1) + 50
                self.moles.append(Mole(x, y))
    
    def handle_events(self):
        """处理事件"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            
            if event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:  # 左键点击
                    mouse_x, mouse_y = event.pos
                    for mole in self.moles:
                        if mole.is_clicked(mouse_x, mouse_y):
                            self.score += 10
            
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE and self.game_over:
                    self.reset_game()
                if event.key == pygame.K_ESCAPE:
                    return False
        
        return True
    
    def update(self):
        """更新游戏逻辑"""
        if self.game_over:
            return
        
        # 更新时间
        elapsed = (pygame.time.get_ticks() - self.start_ticks) / 1000
        self.time_remaining = max(0, GAME_DURATION - elapsed)
        
        if self.time_remaining <= 0:
            self.game_over = True
        
        # 更新地鼠
        for mole in self.moles:
            mole.update()
    
    def draw(self):
        """绘制游戏"""
        self.screen.fill(GREEN)
        
        # 绘制顶部信息栏
        pygame.draw.rect(self.screen, DARK_GREEN, (0, 0, SCREEN_WIDTH, 50))
        
        # 绘制分数
        score_text = self.font_small.render(f"分数: {self.score}", True, WHITE)
        self.screen.blit(score_text, (20, 8))
        
        # 绘制时间
        time_text = self.font_small.render(f"时间: {self.time_remaining:.1f}s", True, WHITE)
        self.screen.blit(time_text, (SCREEN_WIDTH - 250, 8))
        
        # 绘制地鼠
        for mole in self.moles:
            mole.draw(self.screen)
        
        # 绘制游戏结束屏幕
        if self.game_over:
            # 半透明黑色背景
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
            overlay.set_alpha(200)
            overlay.fill(BLACK)
            self.screen.blit(overlay, (0, 0))
            
            # 游戏结束文本
            game_over_text = self.font_large.render("游戏结束!", True, RED)
            score_text = self.font_medium.render(f"最终分数: {self.score}", True, WHITE)
            restart_text = self.font_small.render("按 SPACE 重新开始或 ESC 退出", True, WHITE)
            
            game_over_rect = game_over_text.get_rect(center=(SCREEN_WIDTH // 2, 150))
            score_rect = score_text.get_rect(center=(SCREEN_WIDTH // 2, 250))
            restart_rect = restart_text.get_rect(center=(SCREEN_WIDTH // 2, 350))
            
            self.screen.blit(game_over_text, game_over_rect)
            self.screen.blit(score_text, score_rect)
            self.screen.blit(restart_text, restart_rect)
        
        pygame.display.flip()
    
    def run(self):
        """主游戏循环"""
        running = True
        while running:
            running = self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(FPS)
        
        pygame.quit()

if __name__ == "__main__":
    game = Game()
    game.run()
