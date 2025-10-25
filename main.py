import pygame
import sys
import time

# Initialisation Pygame
pygame.init()

# Constantes
WIDTH, HEIGHT = 800, 600
TOWER_WIDTH = 20
DISK_HEIGHT = 30
MIN_DISK_WIDTH = 60
MAX_DISK_WIDTH = 200
TOWER_HEIGHT = 300
BASE_HEIGHT = 20

# Couleurs
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
GRAY = (200, 200, 200)
COLORS = [RED, GREEN, BLUE, (255, 255, 0), (255, 0, 255), (0, 255, 255)]

class Disk:
    def __init__(self, size, color):
        self.size = size  # 1 = plus petit, n = plus grand
        self.width = MIN_DISK_WIDTH + (size - 1) * ((MAX_DISK_WIDTH - MIN_DISK_WIDTH) // 5)
        self.color = color
        self.selected = False

    def draw(self, screen, x, y):
        color = WHITE if self.selected else self.color
        pygame.draw.rect(screen, color, (x - self.width//2, y, self.width, DISK_HEIGHT))
        pygame.draw.rect(screen, BLACK, (x - self.width//2, y, self.width, DISK_HEIGHT), 2)

class Tower:
    def __init__(self, x, name):
        self.x = x
        self.y_base = HEIGHT - 100
        self.disks = []
        self.name = name

    def add_disk(self, disk):
        self.disks.append(disk)

    def remove_disk(self):
        if self.disks:
            return self.disks.pop()
        return None

    def get_top_disk(self):
        if self.disks:
            return self.disks[-1]
        return None

    def draw(self, screen):
        # Dessiner la base
        pygame.draw.rect(screen, BLACK, (self.x - 100, self.y_base, 200, BASE_HEIGHT))
        
        # Dessiner la tour
        pygame.draw.rect(screen, BLACK, (self.x - TOWER_WIDTH//2, self.y_base - TOWER_HEIGHT, TOWER_WIDTH, TOWER_HEIGHT))
        
        # Dessiner les disques
        for i, disk in enumerate(self.disks):
            y_pos = self.y_base - (i + 1) * DISK_HEIGHT
            disk.draw(screen, self.x, y_pos)
        
        # Dessiner le nom de la tour
        font = pygame.font.SysFont(None, 36)
        text = font.render(self.name, True, BLACK)
        screen.blit(text, (self.x - 10, self.y_base + 30))

class HanoiGame:
    def __init__(self, n_disks=3):
        self.n_disks = n_disks
        self.towers = [
            Tower(200, "A"),
            Tower(400, "B"), 
            Tower(600, "C")
        ]
        self.selected_disk = None
        self.selected_tower = None
        self.moves = 0
        self.solving = False
        self.solution_moves = []
        self.current_solution_index = 0
        
        # Initialiser les disques sur la tour A
        for i in range(n_disks, 0, -1):
            disk = Disk(i, COLORS[(i-1) % len(COLORS)])
            self.towers[0].add_disk(disk)

    def draw(self, screen):
        screen.fill(WHITE)
        
        # Dessiner les tours
        for tower in self.towers:
            tower.draw(screen)
        
        # Afficher le nombre de coups
        font = pygame.font.SysFont(None, 36)
        moves_text = font.render(f"Coup: {self.moves}", True, BLACK)
        screen.blit(moves_text, (20, 20))
        
        # Afficher les instructions
        instr_font = pygame.font.SysFont(None, 24)
        instructions = [
            "Clic gauche: Sélectionner/Déplacer un disque",
            "Espace: Résoudre automatiquement",
            "R: Réinitialiser"
        ]
        for i, instr in enumerate(instructions):
            text = instr_font.render(instr, True, BLACK)
            screen.blit(text, (20, 60 + i * 25))

    def handle_click(self, pos):
        if self.solving:
            return
            
        x, y = pos
        
        # Vérifier si on clique sur une tour
        for i, tower in enumerate(self.towers):
            if abs(x - tower.x) < 100 and tower.y_base - TOWER_HEIGHT < y < tower.y_base:
                if self.selected_disk is None:
                    # Sélectionner le disque du haut
                    top_disk = tower.get_top_disk()
                    if top_disk:
                        self.selected_disk = tower.remove_disk()
                        self.selected_disk.selected = True
                        self.selected_tower = i
                else:
                    # Essayer de déposer le disque
                    top_disk = tower.get_top_disk()
                    if top_disk is None or self.selected_disk.size < top_disk.size:
                        tower.add_disk(self.selected_disk)
                        self.selected_disk.selected = False
                        self.selected_disk = None
                        self.moves += 1
                        self.check_win()
                    else:
                        # Mouvement invalide, remettre le disque
                        self.towers[self.selected_tower].add_disk(self.selected_disk)
                        self.selected_disk.selected = False
                        self.selected_disk = None

    def hanoi_solution(self, n, source, target, auxiliary):
        """Génère la solution récursive"""
        if n == 1:
            self.solution_moves.append((source, target))
        else:
            self.hanoi_solution(n-1, source, auxiliary, target)
            self.solution_moves.append((source, target))
            self.hanoi_solution(n-1, auxiliary, target, source)

    def solve_automatically(self):
        """Démarre la résolution automatique"""
        if not self.solving:
            self.solution_moves = []
            self.hanoi_solution(self.n_disks, 0, 2, 1)  # De A vers C avec B intermédiaire
            self.solving = True
            self.current_solution_index = 0

    def update_auto_solve(self):
        """Met à jour la résolution automatique"""
        if self.solving and self.current_solution_index < len(self.solution_moves):
            if self.selected_disk is None:
                # Prendre le disque de la tour source
                source, target = self.solution_moves[self.current_solution_index]
                self.selected_disk = self.towers[source].remove_disk()
                self.selected_disk.selected = True
                self.selected_tower = source
            else:
                # Déposer le disque sur la tour cible
                source, target = self.solution_moves[self.current_solution_index]
                self.towers[target].add_disk(self.selected_disk)
                self.selected_disk.selected = False
                self.selected_disk = None
                self.moves += 1
                self.current_solution_index += 1
                self.check_win()

    def check_win(self):
        """Vérifie si le joueur a gagné"""
        if len(self.towers[2].disks) == self.n_disks:
            font = pygame.font.SysFont(None, 72)
            text = font.render("BRAVO !", True, GREEN)
            surface = pygame.display.get_surface()
            if surface:
                surface.blit(text, (WIDTH//2 - 100, HEIGHT//2 - 36))
                pygame.display.flip()
                time.sleep(2)

    def reset(self):
        """Réinitialise le jeu"""
        self.__init__(self.n_disks)

# Configuration principale
def main():
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Tour de Hanoï")
    clock = pygame.time.Clock()
    
    game = HanoiGame(3)  # Commencer avec 3 disques
    
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:  # Clic gauche
                    game.handle_click(event.pos)
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    game.solve_automatically()
                elif event.key == pygame.K_r:
                    game.reset()
                elif event.key == pygame.K_1:
                    game.reset()
                    game = HanoiGame(1)
                elif event.key == pygame.K_2:
                    game.reset()
                    game = HanoiGame(2)
                elif event.key == pygame.K_3:
                    game.reset()
                    game = HanoiGame(3)
                elif event.key == pygame.K_4:
                    game.reset()
                    game = HanoiGame(4)
        
        # Mettre à jour la résolution automatique
        game.update_auto_solve()
        
        # Dessiner
        game.draw(screen)
        pygame.display.flip()
        clock.tick(2)  # Limiter à 2 FPS pour la résolution automatique
    
    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()