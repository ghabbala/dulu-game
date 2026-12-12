"""
ui.py - small building blocks for screens: fonts, text and menu buttons.
"""
import pygame

from dulu_game import colors


class Fonts:
    """The game's fonts (pygame's built-in font, so no font files are needed)."""

    def __init__(self):
        self.small = pygame.font.SysFont(None, 20)
        self.normal = pygame.font.SysFont(None, 26)
        self.big = pygame.font.SysFont(None, 40)
        self.huge = pygame.font.SysFont(None, 80)
        self.title = pygame.font.SysFont(None, 150)


def draw_text(surface, msg, pos, font, color=colors.TEXT, anchor="topleft"):
    """Draw one line of text; anchor says which point of it sits at pos."""
    img = font.render(msg, True, color)
    rect = img.get_rect(**{anchor: pos})
    surface.blit(img, rect)
    return rect


def shade(surface, alpha, color=(0, 0, 0)):
    """Darken the whole screen (alpha 0..255), e.g. behind a menu."""
    layer = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
    layer.fill((*color, alpha))
    surface.blit(layer, (0, 0))


def panel(surface, rect, alpha=200):
    """A dark see-through box with a light border, for text over the field."""
    box = pygame.Surface(rect.size, pygame.SRCALPHA)
    box.fill((*colors.PANEL, alpha))
    surface.blit(box, rect)


class Button:
    """A clickable rectangle with a label that lights up under the mouse."""

    def __init__(self, label, center, size=(240, 52), selected=False):
        self.label = label
        self.rect = pygame.Rect(0, 0, *size)
        self.rect.center = center
        self.selected = selected
        self.enabled = True       # False: drawn dimmed (the option does not apply now)

    def hovered(self, mouse=None):
        return self.rect.collidepoint(mouse or pygame.mouse.get_pos())

    def draw(self, surface, font):
        lit = self.enabled and (self.hovered() or self.selected)
        pygame.draw.rect(surface, colors.BUTTON_LIT if lit else colors.BUTTON, self.rect,
                         border_radius=10)
        edge = (colors.DULU_P1 if self.selected else
                colors.BOUNDARY if self.enabled else colors.DISABLED)
        pygame.draw.rect(surface, edge, self.rect, 2, border_radius=10)
        img = font.render(self.label, True, colors.TEXT if self.enabled else colors.DISABLED)
        surface.blit(img, img.get_rect(center=self.rect.center))
