"""
renderer.py - draws a match: the field, the seeds, aiming, the score
panels and the messages along the top.

The Renderer only READS the game's state; it never changes it, so how the
game looks can never change how it plays.
"""
import math

import pygame

from dulu_game import colors, settings
from dulu_game.states import (AIMING, FLYING, GAME_OVER, OPENING, OPENING_RESULT,
                              PLACING, ROLLING, TAKING_SHOT)
from dulu_game.presentation.game_over_screen import draw_game_over
from dulu_game.presentation.ui import draw_text, panel
from dulu_game.world.dulu import wobble_for

KEYS_HINT = "H help   M sound   F11 full screen   R new match   Esc menu"


def pulse(time, low, high, speed=2.0):
    """A value going smoothly back and forth between low and high."""
    return low + (high - low) * abs(((time * speed) % 2) - 1)


class Renderer:
    def __init__(self, game):
        self.game = game
        self.screen = game.screen
        self.fonts = game.fonts

    def text(self, msg, pos, font=None, color=colors.TEXT, anchor="topleft"):
        return draw_text(self.screen, msg, pos, font or self.fonts.normal, color, anchor)

    # --- The whole match ---------------------------------------------------
    def draw_match(self):
        g = self.game
        self.screen.blit(g.field, (0, 0))
        pygame.draw.rect(self.screen, colors.BOUNDARY, g.play_rect, 3)
        self.draw_out_markers()
        if g.opening:
            self.draw_throw_line()
        g.hole.draw(self.screen)
        self.draw_edge_warnings()
        self.draw_turn_marker()
        self.draw_seeds()
        if g.dragging:
            self.draw_aim()
        elif g.cpu_plan is not None and g.player.is_cpu:
            self.draw_aim(g.cpu_plan * max(0.05, g.cpu_aim_progress()))
        g.fx.draw(self.screen)
        if g.state == PLACING:
            self.draw_placing()
        if g.state == OPENING_RESULT:
            self.draw_opening_result()
        for popup in g.popups:
            popup.draw(self.screen)

        self.draw_top_bar()
        self.draw_player_panel(g.players[0], g.play_rect.left, "topleft")
        self.draw_player_panel(g.players[1], g.play_rect.right, "topright")
        # between the two score panels (the top-left is the throwing line's label)
        self.text(f"Ground: {g.ground.name}",
                  (settings.SCREEN_WIDTH // 2, g.play_rect.bottom + 22),
                  self.fonts.small, colors.TEXT, "center")
        if g.state == GAME_OVER:
            self.draw_game_over()
        self.apply_screen_shake()

    def draw_game_over(self):
        g = self.game
        opts = g.options
        against = f"vs Computer ({opts.cpu_level})  -  " if opts.vs_computer else ""
        draw_game_over(self.screen, self.fonts, g.players, g.winner, g.win_reason,
                       f"{against}{g.ground.name}  -  first to {opts.win_score}")
        self.draw_out_markers()          # keep the reason for the loss visible
        g.fx.draw(self.screen)           # confetti on top

    def apply_screen_shake(self):
        shake = self.game.fx.offset()
        if shake != (0, 0):
            frame = self.screen.copy()
            self.screen.fill(colors.BG)
            self.screen.blit(frame, shake)

    # --- Seeds ----------------------------------------------------------------
    def draw_seeds(self):
        dulus = self.game.dulus
        for d in dulus:
            for i, p in enumerate(d.trail):          # faint trail behind fast seeds
                pygame.draw.circle(self.screen, colors.TRAIL, p, 1 + d.radius * (i + 1) / 20)
        for d in dulus:
            d.draw(self.screen)
            d.draw_label(self.screen, self.fonts.small)

    def draw_turn_marker(self):
        """Pulsing ring around the dulu whose turn it is."""
        g = self.game
        if g.state not in TAKING_SHOT or g.dragging:
            return
        d = g.player.dulu
        pygame.draw.circle(self.screen, g.player.color, d.pos,
                           d.radius + pulse(g.time, 4, 7) + 2, 2)

    def draw_edge_warnings(self):
        """Pulsing red glow under a dulu that is close to the line."""
        glow = pulse(self.game.time, 0.5, 1.0, speed=1.5)
        for d in self.game.dulus:
            if self.game.near_edge(d):
                size = d.radius * 2 + 24
                s = pygame.Surface((size, size), pygame.SRCALPHA)
                pygame.draw.circle(s, (*colors.OUT, int(110 * glow)), (size // 2, size // 2),
                                   size // 2)
                self.screen.blit(s, s.get_rect(center=d.pos))

    def draw_out_markers(self):
        """Red cross + 'OUT' on any dulu that has stopped outside the line."""
        for d in self.game.dulus:
            if d.is_out(self.game.play_rect) and not d.is_moving():
                r = d.radius + 8
                x, y = d.pos
                pygame.draw.line(self.screen, colors.OUT, (x - r, y - r), (x + r, y + r), 3)
                pygame.draw.line(self.screen, colors.OUT, (x - r, y + r), (x + r, y - r), 3)
                label_x = min(max(x, 24), settings.SCREEN_WIDTH - 24)
                self.text("OUT", (label_x, y - r - 10), self.fonts.small, colors.OUT, "center")

    # --- Aiming ----------------------------------------------------------------
    def draw_aim(self, drag=None):
        """Show the shot while aiming: dots = direction, cone = likely spread,
        bar = power. drag defaults to the mouse; the CPU passes its own."""
        g = self.game
        d = g.player.dulu
        if drag is None:
            drag = pygame.Vector2(pygame.mouse.get_pos()) - d.pos
        length = min(drag.length(), settings.MAX_DRAG)
        if length < 5:
            return
        direction = -drag.normalize()
        power = length / settings.MAX_DRAG
        for i in range(1, 12):
            pygame.draw.circle(self.screen, colors.AIM,
                               d.pos + direction * (i * 10 * (0.5 + power)), 2)
        # wobble cone: where most shots of this power will actually go
        sigma = (settings.THROW_WOBBLE * power ** 2 if g.state == OPENING
                 else wobble_for(power))
        spread = 2 * sigma
        if spread >= 0.5:
            reach = 110 * (0.5 + power)
            for side in (-spread, spread):
                pygame.draw.line(self.screen, colors.CONE,
                                 d.pos + direction.rotate(side) * 18,
                                 d.pos + direction.rotate(side) * reach, 1)
        self.draw_power_bar(power)

    def draw_power_bar(self, power):
        bar = pygame.Rect(settings.SCREEN_WIDTH // 2 - 100, settings.SCREEN_HEIGHT - 26, 200, 12)
        pygame.draw.rect(self.screen, colors.POWER_BAR_BACK, bar)
        color = (int(255 * power), int(255 * (1 - power * 0.7)), 60)   # green -> red
        pygame.draw.rect(self.screen, color, (bar.x, bar.y, int(bar.width * power), bar.height))
        pygame.draw.rect(self.screen, colors.TEXT, bar, 1)

    # --- Placing (palm rule, out, in the gap) -----------------------------------
    def draw_placing(self):
        """Palm circle around the shooter + ghost dulu under the mouse."""
        g = self.game
        d = g.placer.dulu
        other = g.other_dulu(g.placer)
        if not g.must_place:
            # the palm zone: any part of d inside this circle is 'within a palm'
            pygame.draw.circle(self.screen, colors.PALM, other.pos,
                               other.radius + settings.PALM_DISTANCE, 1)
        pygame.draw.circle(self.screen, g.placer.color, d.pos,
                           d.radius + pulse(g.time, 4, 7) + 2, 2)

        mouse = pygame.mouse.get_pos()
        ghost = pygame.Surface((d.radius * 2 + 4, d.radius * 2 + 4), pygame.SRCALPHA)
        color = colors.PLACE_OK if g.valid_placement(mouse) else colors.PLACE_BAD
        pygame.draw.circle(ghost, (*color, 150), (d.radius + 2, d.radius + 2), d.radius)
        pygame.draw.circle(ghost, (*color, 255), (d.radius + 2, d.radius + 2), d.radius, 2)
        self.screen.blit(ghost, ghost.get_rect(center=mouse))

    # --- Opening throw ---------------------------------------------------------
    def draw_throw_line(self):
        """Dashed throwing line, shown during the opening throw."""
        rect = self.game.play_rect
        x = rect.left + settings.THROW_LINE_OFFSET
        for y in range(rect.top + 8, rect.bottom - 8, 16):
            pygame.draw.line(self.screen, colors.THROW_LINE, (x, y), (x, y + 8), 2)
        self.text("throwing line", (x, rect.top - 4), self.fonts.small, colors.THROW_LINE,
                  "midbottom")

    def draw_opening_result(self):
        """Lines from each dulu to the gap, and a panel saying who starts."""
        g = self.game
        for p in g.players:
            d = p.dulu
            if not d.in_hole and not d.is_out(g.play_rect):
                pygame.draw.line(self.screen, p.color, d.pos, g.hole.pos, 1)
                mid = d.pos.lerp(g.hole.pos, 0.5)
                self.text(f"{d.pos.distance_to(g.hole.pos):.0f}", (mid.x, mid.y - 10),
                          self.fonts.small, p.color, "center")
        res = g.opening_result
        box = self._result_box()
        panel(self.screen, box, 200)
        pygame.draw.rect(self.screen, colors.BOUNDARY, box, 2)
        title = "Throw again!" if res.rethrow else f"{g.players[res.starter].name} starts!"
        color = colors.WARN if res.rethrow else g.players[res.starter].color
        self.text(title, (box.centerx, box.top + 28), self.fonts.big, color, "center")
        self.text(res.reason, (box.centerx, box.top + 66), self.fonts.normal, colors.TEXT,
                  "center")
        self.text("Click to continue", (box.centerx, box.top + 96), self.fonts.small,
                  colors.TEXT, "center")

    def _result_box(self):
        """The result panel goes at the top of the field, or at the bottom if
        it would cover a dulu there (players need to see where they landed)."""
        g = self.game
        box = pygame.Rect(0, 0, 460, 120)
        box.midtop = (settings.SCREEN_WIDTH // 2, g.play_rect.top + 14)

        def clear(r):
            return not any(r.inflate(30, 30).collidepoint(p.dulu.pos) for p in g.players)

        if not clear(box):
            low = box.copy()
            low.midbottom = (settings.SCREEN_WIDTH // 2, g.play_rect.bottom - 14)
            if clear(low):
                return low
        return box

    # --- Text around the field --------------------------------------------------
    def draw_top_bar(self):
        """Whose turn it is and what to do, plus the keys."""
        g = self.game
        left = (g.play_rect.left, 30)
        if g.state in TAKING_SHOT and g.player.is_cpu:
            self.text(f"{g.player.name} is thinking...", left, self.fonts.big, g.player.color)
        elif g.state == PLACING and g.placer.is_cpu:
            self.text(f"{g.placer.name} is moving its dulu...", left, self.fonts.big,
                      g.placer.color)
        elif g.state == AIMING:
            hint = ("get into the gap" if not g.player.has_entered_gap else
                    "drop into the gap or hit" if g.player.can_score_hole else
                    f"hit {g.opponent.name} to reopen the gap")
            self.text(f"{g.player.name}'s turn  -  {hint}", left, self.fonts.big, g.player.color)
        elif g.state == PLACING:
            name = g.placer.name
            msg = (f"{name}: your dulu fell into the gap - click to place it elsewhere"
                   if g.must_place and g.must_place_reason == "gap" else
                   f"{name}: click inside the line to put your dulu back" if g.must_place else
                   f"{name}: click to place your dulu, or SPACE to leave it")
            self.text(msg, left, self.fonts.normal, g.placer.color)
        elif g.state == OPENING:
            self.text(f"Opening throw  -  {g.player.name}: drag back and throw at the gap",
                      left, self.fonts.normal, g.player.color)
        elif g.state in (ROLLING, FLYING):
            self.text("...", left, self.fonts.big, colors.TEXT)
        keys = ("(sound off)   " if g.sounds.muted else "") + KEYS_HINT
        # own line just above the field, so long turn prompts never overlap it
        self.text(keys, (g.play_rect.right, g.play_rect.top - 6), self.fonts.small,
                  colors.TEXT, "bottomright")

    def draw_player_panel(self, player, x, anchor):
        """Score and gap status for one player, under the play area."""
        g = self.game
        y = g.play_rect.bottom + 12
        img = self.fonts.big.render(f"{player.name}   {player.score} / {g.options.win_score}",
                                    True, player.color)
        bounce = g.score_pulse.get(player, 0)
        if bounce > 0:                              # just scored: grow, then settle
            k = 1 + 0.35 * math.sin(math.pi * bounce / 0.5)
            img = pygame.transform.smoothscale(img, (int(img.get_width() * k),
                                                     int(img.get_height() * k)))
        self.screen.blit(img, img.get_rect(**{anchor: (x, y - (img.get_height() - 28) // 2)}))
        entered = "been in gap" if player.has_entered_gap else "not in gap yet"
        gap = "gap OPEN" if player.can_score_hole else "gap LOCKED"
        warn = "  |  NEAR THE EDGE!" if g.near_edge(player.dulu) else ""
        self.text(f"{entered}  |  {gap}{warn}", (x, y + 32), self.fonts.small,
                  colors.OUT if warn else colors.TEXT, anchor)
