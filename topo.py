import pygame
import sys
import random

# --- Constantes ---
SCREEN_WIDTH = 400
SCREEN_HEIGHT = 600
FPS = 60

# Colores (R, G, B)
COLOR_CIELO = (135, 206, 235)
COLOR_PASTO = (34, 139, 34)
COLOR_TIERRA = (139, 69, 19)
COLOR_TOPO = (85, 53, 15)
COLOR_MONEDA = (255, 215, 0) # Color dorado
COLOR_ROCA = (128, 128, 128) # Color gris piedra
COLOR_BLANCO = (255, 255, 255)
COLOR_NEGRO = (0, 0, 0)
COLOR_ROJO = (200, 0, 0)

# Físicas del juego
VELOCIDAD_JUEGO = 3 # Velocidad a la que se mueven los objetos
LIMITE_TIERRA = 120 # Posición Y donde empieza la tierra

# --- Clases ---

class Topo:
    """
    Representa al jugador (el topo).
    """
    def __init__(self, x, y, width, height):
        self.rect = pygame.Rect(x, y, width, height)
        self.color = COLOR_TOPO
        self.velocidad = 5
        
        # --- Variables de Animación ---
        self.original_height = height
        self.animation_timer = pygame.time.get_ticks()
        self.animation_speed = 150 # milisegundos por 'frame'
        self.is_anim_frame_one = True # Para alternar entre dos 'frames'

    def mover(self, dy):
        """
        Mueve el topo verticalmente (cambio en y).
        """
        self.rect.y += dy * self.velocidad

        # --- Límites de la pantalla ---
        if self.rect.top < LIMITE_TIERRA:
            self.rect.top = LIMITE_TIERRA
        if self.rect.bottom > SCREEN_HEIGHT:
            self.rect.bottom = SCREEN_HEIGHT

    def update_animation(self):
        """
        Actualiza el 'frame' de la animación basado en el tiempo.
        """
        now = pygame.time.get_ticks()
        if now - self.animation_timer > self.animation_speed:
            self.animation_timer = now
            self.is_anim_frame_one = not self.is_anim_frame_one

    def dibujar(self, screen):
        """
        Dibuja el topo en la pantalla, con animación simulada.
        """
        current_rect = self.rect.copy() 
        if not self.is_anim_frame_one:
            current_rect.height = self.original_height - 5
            current_rect.centery = self.rect.centery 
        
        pygame.draw.rect(screen, self.color, current_rect, border_radius=8)

    def reset(self, x, y):
        """ Resetea la posición del topo """
        self.rect.x = x
        self.rect.y = y


class Moneda:
    """
    Representa una moneda coleccionable.
    """
    def __init__(self, y, velocidad):
        self.width = 20
        self.height = 20
        self.rect = pygame.Rect(SCREEN_WIDTH, y, self.width, self.height)
        self.color = COLOR_MONEDA
        self.velocidad = velocidad

    def actualizar(self):
        """ Mueve la moneda hacia la izquierda. """
        self.rect.x -= self.velocidad

    def dibujar(self, screen):
        pygame.draw.ellipse(screen, self.color, self.rect)


class Piedra:
    """
    Representa un obstáculo (piedra).
    """
    def __init__(self, y, velocidad):
        self.width = 30
        self.height = 30
        # Hacemos que la 'hitbox' sea un poco más pequeña que el visual
        self.rect = pygame.Rect(SCREEN_WIDTH, y, self.width - 5, self.height - 5)
        self.color = COLOR_ROCA
        self.velocidad = velocidad

    def actualizar(self):
        """ Mueve la piedra hacia la izquierda. """
        self.rect.x -= self.velocidad

    def dibujar(self, screen):
        # Dibujamos un rectángulo con bordes redondeados
        pygame.draw.rect(screen, self.color, self.rect, border_radius=4)


# --- Funciones ---

def dibujar_fondo(screen):
    """
    Dibuja el entorno (cielo, pasto, tierra).
    """
    screen.fill(COLOR_TIERRA)
    pygame.draw.rect(screen, COLOR_CIELO, (0, 0, SCREEN_WIDTH, 100))
    pygame.draw.rect(screen, COLOR_PASTO, (0, 100, SCREEN_WIDTH, 20))

def centrar_texto(texto_surf, rect_surf):
    """
    Calcula la posición para centrar una superficie de texto dentro de un rectángulo.
    """
    texto_rect = texto_surf.get_rect()
    texto_rect.center = rect_surf.center
    return texto_rect.topleft


def main():
    """
    Función principal del juego.
    """
    pygame.init()
    pygame.font.init()

    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("Juego del Topo")
    
    # --- Fuentes ---
    fuente_ui = pygame.font.SysFont(None, 36)
    fuente_pausa = pygame.font.SysFont(None, 72)
    fuente_game_over = pygame.font.SysFont(None, 72)
    fuente_boton = pygame.font.SysFont(None, 48)

    clock = pygame.time.Clock()

    # --- Variables del Juego ---
    topo = Topo(50, SCREEN_HEIGHT // 2, 40, 30)
    
    monedas = []
    piedras = []
    score = 0
    vidas = 3
    
    tiempo_ultima_moneda = pygame.time.get_ticks()
    tiempo_ultima_piedra = pygame.time.get_ticks()
    intervalo_moneda = 1500
    intervalo_piedra = 2200 # Que las piedras salgan con menos frecuencia

    # --- Estados del Juego ---
    game_state = "JUGANDO" # Puede ser "JUGANDO", "PAUSA", "GAME_OVER"
    is_paused = False

    running = True
    while running:
        
        # --- Manejo de Eventos (Se maneja siempre) ---
        eventos = pygame.event.get()
        for event in eventos:
            if event.type == pygame.QUIT:
                running = False
            
            # Evento para pausar (solo si estamos jugando)
            if event.type == pygame.KEYDOWN and game_state == "JUGANDO":
                if event.key == pygame.K_p:
                    is_paused = not is_paused # Alterna el estado de pausa

            # Eventos de ratón (solo para Game Over)
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and game_state == "GAME_OVER":
                # Definimos los rects de los botones aquí para comprobar colisión
                reiniciar_rect = pygame.Rect(SCREEN_WIDTH // 2 - 100, SCREEN_HEIGHT // 2, 200, 50)
                salir_rect = pygame.Rect(SCREEN_WIDTH // 2 - 100, SCREEN_HEIGHT // 2 + 70, 200, 50)

                if reiniciar_rect.collidepoint(event.pos):
                    # --- Resetea el juego ---
                    game_state = "JUGANDO"
                    is_paused = False
                    vidas = 3
                    score = 0
                    monedas = []
                    piedras = []
                    topo.reset(50, SCREEN_HEIGHT // 2)
                    tiempo_ultima_moneda = pygame.time.get_ticks()
                    tiempo_ultima_piedra = pygame.time.get_ticks()
                
                if salir_rect.collidepoint(event.pos):
                    running = False


        # --- Lógica del Juego (Solo si estamos JUGANDO) ---
        if game_state == "JUGANDO":
            
            if not is_paused:
                # --- a. Mover al Topo ---
                keys = pygame.key.get_pressed()
                dy = 0 
                if keys[pygame.K_UP] or keys[pygame.K_w]: dy = -1
                elif keys[pygame.K_DOWN] or keys[pygame.K_s]: dy = 1
                topo.mover(dy)
                
                # --- b. Actualizar Animación del Topo ---
                topo.update_animation()

                # --- c. Generar Monedas y Piedras ---
                tiempo_actual = pygame.time.get_ticks()
                
                # Monedas
                if tiempo_actual - tiempo_ultima_moneda > intervalo_moneda:
                    y_moneda = random.randint(LIMITE_TIERRA + 10, SCREEN_HEIGHT - 30)
                    monedas.append(Moneda(y_moneda, VELOCIDAD_JUEGO))
                    tiempo_ultima_moneda = tiempo_actual
                    intervalo_moneda = random.randint(1200, 2000)
                
                # Piedras
                if tiempo_actual - tiempo_ultima_piedra > intervalo_piedra:
                    y_piedra = random.randint(LIMITE_TIERRA + 10, SCREEN_HEIGHT - 30)
                    piedras.append(Piedra(y_piedra, VELOCIDAD_JUEGO))
                    tiempo_ultima_piedra = tiempo_actual
                    intervalo_piedra = random.randint(1800, 2500)

                # --- d. Actualizar Objetos y Colisiones ---
                
                # Monedas
                monedas_a_eliminar = []
                for moneda in monedas:
                    moneda.actualizar()
                    if topo.rect.colliderect(moneda.rect):
                        score += 1
                        monedas_a_eliminar.append(moneda)
                    elif moneda.rect.right < 0:
                        monedas_a_eliminar.append(moneda)
                for moneda in monedas_a_eliminar: monedas.remove(moneda)
                
                # Piedras
                piedras_a_eliminar = []
                for piedra in piedras:
                    piedra.actualizar()
                    if topo.rect.colliderect(piedra.rect):
                        vidas -= 1
                        piedras_a_eliminar.append(piedra)
                        # Comprobar si es Game Over
                        if vidas <= 0:
                            game_state = "GAME_OVER"
                    elif piedra.rect.right < 0:
                        piedras_a_eliminar.append(piedra)
                for piedra in piedras_a_eliminar: piedras.remove(piedra)

            # --- 3. Dibujo (JUGANDO) ---
            dibujar_fondo(screen)
            for moneda in monedas: moneda.dibujar(screen)
            for piedra in piedras: piedra.dibujar(screen)
            topo.dibujar(screen)
            
            # Dibujar UI (Score y Vidas)
            texto_score = fuente_ui.render(f"Score: {score}", True, COLOR_BLANCO)
            screen.blit(texto_score, (10, 10))
            
            texto_vidas = fuente_ui.render(f"Vidas: {vidas}", True, COLOR_ROJO)
            texto_vidas_rect = texto_vidas.get_rect(topright=(SCREEN_WIDTH - 10, 10))
            screen.blit(texto_vidas, texto_vidas_rect)
            
            # Pantalla de Pausa
            if is_paused:
                overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
                overlay.fill((0, 0, 0, 150))
                screen.blit(overlay, (0, 0))
                texto_pausa = fuente_pausa.render("PAUSA", True, COLOR_BLANCO)
                texto_rect = texto_pausa.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
                screen.blit(texto_pausa, texto_rect)

        # --- Lógica y Dibujo (GAME OVER) ---
        elif game_state == "GAME_OVER":
            # Dibujamos el estado final del juego "congelado"
            dibujar_fondo(screen)
            for moneda in monedas: moneda.dibujar(screen)
            for piedra in piedras: piedra.dibujar(screen)
            topo.dibujar(screen)
            texto_score = fuente_ui.render(f"Score: {score}", True, COLOR_BLANCO)
            screen.blit(texto_score, (10, 10))
            texto_vidas = fuente_ui.render(f"Vidas: 0", True, COLOR_ROJO)
            texto_vidas_rect = texto_vidas.get_rect(topright=(SCREEN_WIDTH - 10, 10))
            screen.blit(texto_vidas, texto_vidas_rect)

            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 180))
            screen.blit(overlay, (0, 0))

            texto_go = fuente_game_over.render("GAME OVER", True, COLOR_ROJO)
            texto_go_rect = texto_go.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 100))
            screen.blit(texto_go, texto_go_rect)

            reiniciar_rect = pygame.Rect(SCREEN_WIDTH // 2 - 100, SCREEN_HEIGHT // 2, 200, 50)
            pygame.draw.rect(screen, COLOR_BLANCO, reiniciar_rect, border_radius=10)
            texto_reiniciar = fuente_boton.render("Reiniciar", True, COLOR_NEGRO)
            screen.blit(texto_reiniciar, centrar_texto(texto_reiniciar, reiniciar_rect))

            salir_rect = pygame.Rect(SCREEN_WIDTH // 2 - 100, SCREEN_HEIGHT // 2 + 70, 200, 50)
            pygame.draw.rect(screen, COLOR_BLANCO, salir_rect, border_radius=10)
            texto_salir = fuente_boton.render("Salir", True, COLOR_NEGRO)
            screen.blit(texto_salir, centrar_texto(texto_salir, salir_rect))

        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()