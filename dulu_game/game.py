"""
game.py - the Game class: the window, the game loop, input, and the flow
of a match through its states (see states.py for the state diagram).

What happens where:
  * rules (scoring, turns, who starts)  -> logic/rules.py
  * how seeds move, the hole, dips/bumps -> world/
  * the computer opponent's decisions     -> logic/ai.py
  * everything drawn on screen            -> presentation/
This class connects them: it turns mouse clicks into shots, runs the
physics while seeds move, asks the rules what a shot was worth, and
moves the game on to the next state.
"""
import os

import pygame

from dulu_game import colors, settings
from dulu_game.logic.ai import ComputerPlayer
from dulu_game.logic.player import Player
from dulu_game.logic.rules import (apply_opening_gap_rule, judge_flick, judge_opening,
                                   must_leave_gap, palm_rule_applies)
from dulu_game.options import MatchOptions
from dulu_game.presentation.background import draw_field
from dulu_game.presentation.effects import Effects, Popup
from dulu_game.presentation.help_screen import draw_help
from dulu_game.presentation.renderer import Renderer
from dulu_game.presentation.sound import Sounds
from dulu_game.presentation.title_screen import TitleScreen
from dulu_game.presentation.ui import Fonts
from dulu_game.states import (AIMING, FLYING, GAME_OVER, HELP, MENU_STATES, OPENING,
                              OPENING_RESULT, PLACING, ROLLING, TAKING_SHOT, TITLE)
from dulu_game.world.dulu import Dulu
from dulu_game.world.grounds import ground_named
from dulu_game.world.hole import Hole
from dulu_game.world.physics import resolve_collision
from dulu_game.world.terrain import Bump, Dip, apply_rough_edge, make_terrain

V = pygame.Vector2


class Game:
    # ======================================================================
    # Setting up
    # ======================================================================
    def __init__(self):
        pygame.mixer.pre_init(22050, -16, 1, 512)     # small buffer: sounds play at once
        pygame.init()
        self.screen = self.open_window()
        self.clock = pygame.time.Clock()
        self.fonts = Fonts()
        self.sounds = Sounds()
        self.fx = Effects((settings.SCREEN_WIDTH, settings.SCREEN_HEIGHT))
        self.options = MatchOptions()
        self.title_screen = TitleScreen(self.options)
        self.renderer = Renderer(self)
        self.cpu = ComputerPlayer()

        self.play_rect = pygame.Rect(settings.PLAY_AREA)
        self.hole = Hole(*self.play_rect.center)
        self.running = True
        self.time = 0.0                  # seconds since start (for pulsing effects)
        self.last_hit_sound = -1.0       # when the last 'tock' was played
        self.help_return = TITLE         # the state to go back to from the help screen
        self.new_match()                 # so the start screen has a field behind it
        self.state = TITLE               # the game opens on the start screen

    def open_window(self):
        """
        The game is always drawn at SCREEN_WIDTH x SCREEN_HEIGHT. SCALED lets
        pygame stretch that picture to any window or screen size (keeping its
        shape, with bars at the sides if needed) and converts mouse positions
        back to game coordinates, so physics, layout and aiming never change.
        RESIZABLE gives the window its maximise button and draggable edges.
        """
        self._set_window_icon()
        size = (settings.SCREEN_WIDTH, settings.SCREEN_HEIGHT)
        flags = pygame.SCALED | pygame.RESIZABLE
        headless = os.environ.get("SDL_VIDEODRIVER") == "dummy"   # automated tests
        if settings.START_FULLSCREEN and not headless:
            flags |= pygame.FULLSCREEN
        try:
            screen = pygame.display.set_mode(size, flags)
        except pygame.error:
            screen = pygame.display.set_mode(size)     # very old drivers: plain window
        pygame.display.set_caption(settings.TITLE_TEXT)
        return screen

    @staticmethod
    def _set_window_icon():
        icon = pygame.Surface((32, 32), pygame.SRCALPHA)
        pygame.draw.circle(icon, colors.DULU_P1, (16, 16), 14)
        pygame.draw.circle(icon, colors.DULU_OUTLINE, (16, 16), 14, 2)
        pygame.display.set_icon(icon)

    @staticmethod
    def toggle_fullscreen():
        try:
            pygame.display.toggle_fullscreen()
        except pygame.error:
            pass                                       # not supported here: stay as is

    # ======================================================================
    # A new match
    # ======================================================================
    def new_match(self):
        """Players, ground and scores for a new match, then the opening throw."""
        self.players = self._make_players()
        self.cpu.level = self.options.cpu_level
        self.cpu_timer, self.cpu_plan = 0.0, None
        self.fx.clear()
        self.score_pulse = {}            # player -> seconds left of the score 'bounce'
        self.popups = []                 # floating messages

        # The chosen ground ("Surprise me" picks one now), with new dips and
        # bumps every match, never covering the hole or the throwing spots.
        self.ground = ground_named(self.options.ground_choice)
        for p in self.players:
            p.dulu.friction = self.ground.friction
        keep_clear = [(self.hole.pos, self.hole.radius + 20)] + \
                     [(self.throw_spot(i), p.dulu.radius + 20) for i, p in enumerate(self.players)]
        self.terrain = (make_terrain(self.play_rect, keep_clear, ground=self.ground)
                        if settings.TERRAIN_ENABLED else [])
        self.field = draw_field(self.play_rect, self.ground, self.terrain)

        self.current = 0                 # index of whose turn it is
        self.dragging = False            # the mouse is pulling back a dulu
        self.events = []                 # what happened during this flick ("hit", "gap", ...)
        self.winner = None
        self.win_reason = ""
        self.placer = None               # player allowed to move their dulu (PLACING)
        self.must_place = False          # True: the dulu must be moved (no "leave it")
        self.must_place_reason = ""      # "out" or "gap"
        self.start_opening()
        self.say(f"{self.ground.name}:  {self.ground.blurb.lower()}",
                 self.play_rect.center + V(0, -40), colors.SCORE_POPUP, delay=0.3)

    def _make_players(self):
        p1 = Player("P1", colors.DULU_P1,
                    Dulu(*self.throw_spot(0), colors.DULU_P1, "P1",
                         image=settings.SEED_IMAGES[0], ring=colors.DULU_P1))
        p2 = Player("P2", colors.DULU_P2_TEXT,
                    Dulu(*self.throw_spot(1), colors.DULU_P2, "P2",
                         image=settings.SEED_IMAGES[1], ring=colors.DULU_P2_TEXT))
        if self.options.vs_computer:
            p2.name = p2.dulu.name = "CPU"
            p2.is_cpu = True
        return [p1, p2]

    def throw_spot(self, index):
        """Where player 'index' stands on the throwing line."""
        x = self.play_rect.left + settings.THROW_LINE_OFFSET
        spread = settings.THROW_SPOT_SPREAD
        return V(x, self.play_rect.centery + (-spread if index == 0 else spread))

    # ======================================================================
    # Opening throw (Milestone 8): who starts?
    # ======================================================================
    def start_opening(self):
        """Both dulus back on the throwing line; P1 throws first."""
        for i, p in enumerate(self.players):
            d = p.dulu
            d.pos.update(self.throw_spot(i))
            d.stop()
            d.in_hole, d.can_drop, d.flight, d.height = False, True, None, 0.0
        self.opening = True              # True until the opening throw is decided
        self.opening_result = None
        self.current = 0
        self.state = OPENING
        self.say("Opening throw!  Closest to the gap starts",
                 self.play_rect.center + V(0, -70), colors.TEXT)

    def end_of_throw(self):
        """A thrown dulu has stopped: next thrower, or decide who starts."""
        if self.current == 0:
            self.current = 1
            self.state = OPENING
            self.say(f"{self.player.name} throws", self.player.dulu.pos + V(40, 30), colors.TEXT)
            return
        self.opening_result = judge_opening(
            names=[p.name for p in self.players],
            in_gap=[p.dulu.in_hole for p in self.players],
            out=[p.dulu.is_out(self.play_rect) for p in self.players],
            distance=[p.dulu.pos.distance_to(self.hole.pos) for p in self.players])
        self.state = OPENING_RESULT

    def finish_opening(self):
        """Player clicked on the result: rethrow, or start the match."""
        result = self.opening_result
        if result.rethrow:
            self.start_opening()
            return
        for i, p in enumerate(self.players):
            if p.dulu.is_out(self.play_rect):         # out: start from the line
                p.dulu.pos.update(self.throw_spot(i))
                p.dulu.stop()
        starter = self.players[result.starter]
        if starter.dulu.in_hole:
            apply_opening_gap_rule(starter, settings.OPENING_GAP_RULE)
        self.opening = False
        self.opening_result = None
        self.current = result.starter
        self.state = AIMING
        self.say(f"{starter.name} starts", starter.dulu.pos + V(0, -40), colors.TEXT)

    # ======================================================================
    # Flicking: shot, physics, and judging the result
    # ======================================================================
    def release_shot(self, drag):
        """Throw (opening) or flick with this drag. Used by mouse and CPU."""
        dulu = self.player.dulu
        power = min(drag.length(), settings.MAX_DRAG) / settings.MAX_DRAG
        if self.state == OPENING:
            if not dulu.throw(drag, self.screen.get_rect()):
                return
            next_state = FLYING
        else:
            dulu.flick(drag)
            if not dulu.is_moving():
                return                                 # tiny drag: no shot
            next_state = ROLLING
        self.sounds.play("flick", power)
        self.events = []
        self.state = next_state

    def physics_step(self, dt):
        """One small slice of time: slopes, movement, collisions, the hole."""
        for d in self.dulus:
            for feature in self.terrain:
                feature.apply(d, dt)
            apply_rough_edge(d, self.play_rect, dt)
            self.hole.apply_slope(d, dt)
            d.update(dt, self.screen.get_rect())
        self._collide_seeds()
        for d in self.dulus:
            self.hole.update(d)
        self._drop_into_hole()

    def _collide_seeds(self):
        shooter, target = self.player.dulu, self.opponent.dulu
        # opening throw: a dulu already sitting in the gap is below ground,
        # so a second dulu can drop in on top of it instead of knocking it out
        sunk = self.opening and (shooter.in_hole or target.in_hole)
        closing = (shooter.vel - target.vel).length()
        if sunk or self.rolls_over(shooter, target) or not resolve_collision(shooter, target):
            return
        shooter.flash = target.flash = 0.3
        contact = shooter.pos.lerp(target.pos, 0.5)
        self.fx.burst(contact, colors.CHIPS, count=int(8 + closing / 40), speed=50 + closing / 5,
                      size=3.2, life=0.45)
        if closing > 350:                       # a really hard knock
            self.fx.shake(min(5, closing / 120))
        if self.time - self.last_hit_sound > 0.08:      # one 'tock' per knock
            self.last_hit_sound = self.time
            self.sounds.play("hit", (shooter.vel.length() + target.vel.length()) / 500)
        if "hit" not in self.events:            # count once per flick
            self.events.append("hit")

    def _drop_into_hole(self):
        shooter, target = self.player.dulu, self.opponent.dulu
        for d in self.dulus:
            other = target if d is shooter else shooter
            # in the opening throw both dulus may end up in the gap (rethrow)
            if not ((self.opening or not other.in_hole) and self.hole.try_capture(d)):
                continue
            self.sounds.play("gap")
            self.fx.ripple(self.hole.pos, colors.SCORE_POPUP)
            self.fx.burst(self.hole.pos, colors.DUST_DARK, count=10, speed=70, size=3, life=0.5)
            if other.in_hole:
                d.pos += V(7, 5)                 # show both seeds in the gap
            # The shooter's drop is scored by the rules. If the shooter
            # knocks the opponent's dulu in, the opponent must take it
            # out and place it elsewhere once everything has stopped.
            if d is shooter:
                self.events.append("gap")
            elif not self.opening:
                self.events.append("knocked_in")

    def end_of_flick(self):
        """Every dulu has stopped: apply the rules, then the next turn."""
        result = judge_flick(self.player, self.opponent, self.events, self.options.win_score,
                             shooter_out=self.player.dulu.is_out(self.play_rect),
                             opponent_out=self.opponent.dulu.is_out(self.play_rect))
        self.player.stats.record_flick(result.scored)
        self._show_flick_messages(result)
        if result.points > 0:
            self.score_pulse[self.player] = 0.5          # make the score bounce
        if result.winner:
            self._win(result)
            return

        shooter, hit_player = self.player, self.opponent   # before the turn changes
        if not result.keep_turn:
            self.current = 1 - self.current
            if not result.replace_opponent:  # (that case has its own message)
                self.say(f"{self.player.name}'s turn", self.player.dulu.pos + V(0, 40),
                         colors.TEXT, delay=0.4)
        self._after_flick(result, shooter, hit_player)

    def _show_flick_messages(self, result):
        where = self.player.dulu.pos + V(0, -34)
        for i, msg in enumerate(result.messages):
            color = (colors.SCORE_POPUP if msg.startswith("+1") else
                     colors.OUT if msg in ("OUT!", "Knock-out!") else colors.WARN)
            self.say(msg, where + V(0, -26 * i), color, delay=0.15 * i)

    def _win(self, result):
        self.sounds.play("win")
        self.fx.confetti(settings.SCREEN_WIDTH,
                         [result.winner.color, colors.TEXT, colors.SCORE_POPUP])
        self.winner = result.winner
        self.win_reason = result.win_reason
        self.state = GAME_OVER

    def _after_flick(self, result, shooter, hit_player):
        """Does someone have to move their dulu before the next flick?"""
        if must_leave_gap(self.events) and hit_player.dulu.in_hole:
            # the opponent's dulu was knocked into the gap: it may not stay
            # there, its owner must pick it up and place it somewhere else
            self.start_placing(hit_player, must="gap",
                               message=f"{hit_player.name}'s dulu fell into the gap"
                                       " - place it somewhere else")
        elif result.replace_opponent:
            # knock-out before the shooter has been in the gap: put it back
            self.sounds.play("out")
            self.start_placing(hit_player, must="out",
                               message=f"{hit_player.name}: put your dulu back inside the line")
        elif palm_rule_applies(self.events, self.gap_between(shooter.dulu, hit_player.dulu),
                               settings.PALM_DISTANCE):
            self.start_placing(hit_player)
            self.say(f"Palm rule!  {hit_player.name} may move their dulu",
                     hit_player.dulu.pos + V(0, -60), colors.PALM, delay=0.3)
        else:
            self.state = AIMING

    # ======================================================================
    # Placing a dulu (palm rule, early knock-out, knocked into the gap)
    # ======================================================================
    def start_placing(self, player, must="", message=None):
        """must = "" (may move it), "gap" or "out" (must move it)."""
        self.placer = player
        self.must_place, self.must_place_reason = bool(must), must
        self.state = PLACING
        if message:
            self.say(message, self.play_rect.center + V(0, -60), colors.PALM, delay=0.3)

    def valid_placement(self, pos):
        """A dulu may be placed fully inside the line, clear of the hole,
        the other dulu and the tops of bumps (dips are allowed: a good
        hiding place!)."""
        pos = V(pos)
        d = self.placer.dulu
        inside = self.play_rect.inflate(-2 * d.radius, -2 * d.radius)
        clearance = settings.PLACE_CLEARANCE
        return (inside.collidepoint(pos)
                and pos.distance_to(self.hole.pos) >= self.hole.radius + d.radius + clearance
                and pos.distance_to(self.other_dulu(self.placer).pos) >= 2 * d.radius + clearance
                and not any(isinstance(f, Bump) and f.contains(pos) for f in self.terrain))

    def try_place(self, pos):
        if not self.valid_placement(pos):
            self.say("Can't place it there", pos, colors.PLACE_BAD)
            return
        d = self.placer.dulu
        d.pos.update(pos)
        d.stop()
        d.in_hole = False
        d.can_drop = True
        self.sounds.play("tick")
        self.finish_placing(moved=True)

    def finish_placing(self, moved):
        if not moved and self.must_place:
            msg = ("Your dulu cannot stay in the gap - click to place it elsewhere"
                   if self.must_place_reason == "gap" else
                   "Your dulu is out - click inside the line to put it back")
            self.say(msg, self.play_rect.center, colors.PLACE_BAD)
            return
        if not moved:
            self.say(f"{self.placer.name} leaves it there",
                     self.placer.dulu.pos + V(0, -40), colors.TEXT)
        self.placer = None
        self.must_place, self.must_place_reason = False, ""
        self.state = AIMING

    # ======================================================================
    # Computer opponent
    # ======================================================================
    def cpu_aim_progress(self):
        """0..1 while the CPU is visibly pulling back its shot."""
        t = (self.cpu_timer - settings.CPU_THINK_TIME) / settings.CPU_AIM_TIME
        return max(0.0, min(1.0, t))

    def update_cpu(self, dt):
        """Let the CPU take its turn: think, show its aim, then release."""
        if self.state in TAKING_SHOT and self.player.is_cpu:
            self.cpu_timer += dt
            if self.cpu_plan is None and self.cpu_timer >= settings.CPU_THINK_TIME:
                self.cpu_plan = (self.cpu.plan_throw(self) if self.state == OPENING
                                 else self.cpu.plan_flick(self))
            if self.cpu_timer >= settings.CPU_THINK_TIME + settings.CPU_AIM_TIME:
                plan = self.cpu_plan
                self.cpu_timer, self.cpu_plan = 0.0, None
                self.release_shot(plan)
        elif self.state == PLACING and self.placer.is_cpu:
            self.cpu_timer += dt
            if self.cpu_timer >= settings.CPU_THINK_TIME:
                self.cpu_timer = 0.0
                spot = self.cpu.plan_placement(self)
                if spot is not None:
                    self.try_place(spot)
                else:
                    self.finish_placing(moved=False)
        elif self.state == OPENING_RESULT and all(p.is_cpu for p in self.players):
            self.cpu_timer += dt                       # CPU against CPU (testing)
            if self.cpu_timer >= settings.CPU_THINK_TIME:
                self.cpu_timer = 0.0
                self.finish_opening()
        else:
            self.cpu_timer, self.cpu_plan = 0.0, None

    # ======================================================================
    # Questions about the match (used by the rules, the CPU and the drawing)
    # ======================================================================
    @property
    def player(self):
        """The player whose turn it is."""
        return self.players[self.current]

    @property
    def opponent(self):
        return self.players[1 - self.current]

    @property
    def dulus(self):
        return [p.dulu for p in self.players]

    def other_dulu(self, player):
        """The dulu that does NOT belong to this player."""
        return next(p.dulu for p in self.players if p is not player)

    def all_stopped(self):
        return not any(d.is_moving() for d in self.dulus)

    def hiding_dip(self, dulu):
        """The dip this dulu is hidden in, or None."""
        return next((f for f in self.terrain if isinstance(f, Dip) and f.hides(dulu)), None)

    def rolls_over(self, shooter, target):
        """A fast shot passes over a dulu hidden deep in a dip."""
        return (self.hiding_dip(target) is not None and
                shooter.vel.length() > settings.DIP_SKIP_SPEED)

    @staticmethod
    def gap_between(a, b):
        """Distance between two dulus, edge to edge (for the palm rule)."""
        return a.pos.distance_to(b.pos) - a.radius - b.radius

    def near_edge(self, dulu):
        """A resting dulu inside the line but within EDGE_WARNING of it."""
        if dulu.is_moving() or dulu.is_out(self.play_rect):
            return False
        r = self.play_rect
        return min(dulu.pos.x - r.left, r.right - dulu.pos.x,
                   dulu.pos.y - r.top, r.bottom - dulu.pos.y) < settings.EDGE_WARNING

    def say(self, text, pos, color=colors.SCORE_POPUP, delay=0.0):
        """Show a floating message, kept on screen even at the very edge."""
        half = self.fonts.normal.size(text)[0] // 2 + 10
        x = min(max(pos[0], half), settings.SCREEN_WIDTH - half)
        y = min(max(pos[1], 20), settings.SCREEN_HEIGHT - 20)
        self.popups.append(Popup(text, (x, y), self.fonts.normal, color, delay=delay))

    # ======================================================================
    # Moving between screens
    # ======================================================================
    def start_game(self):
        self.sounds.play("tick")
        self.new_match()

    def open_help(self):
        self.sounds.play("tick")
        self.help_return = self.state
        self.dragging = False
        self.state = HELP

    def close_help(self):
        self.sounds.play("tick")
        self.state = self.help_return

    def to_title(self):
        self.sounds.play("tick")
        self.dragging = False
        self.state = TITLE

    # ======================================================================
    # Input
    # ======================================================================
    def handle_events(self):
        for event in pygame.event.get():
            if not self._handle_global_event(event):
                handler = {TITLE: self._title_event, HELP: self._help_event}.get(
                    self.state, self._match_event)
                handler(event)

    def _handle_global_event(self, event):
        """Events that work on every screen. Returns True if it was used."""
        if event.type == pygame.QUIT:
            self.running = False
        elif event.type == pygame.KEYDOWN and event.key == pygame.K_m:
            self.sounds.toggle_mute()
        elif event.type == pygame.KEYDOWN and event.key == pygame.K_F11:
            self.toggle_fullscreen()
        elif event.type == pygame.WINDOWMINIMIZED:
            # minimised during a match: pause it behind the help screen
            if self.state not in (TITLE, HELP, GAME_OVER):
                self.open_help()
        else:
            return False
        return True

    def _title_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.running = False
            elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                self.start_game()
            elif event.key == pygame.K_h:
                self.open_help()
            elif event.key in (pygame.K_g, pygame.K_RIGHT):
                self.options.next_ground()
            elif event.key == pygame.K_LEFT:
                self.options.next_ground(-1)
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button in (1, 3):
            action = self.title_screen.click(event.pos, right_button=event.button == 3)
            if action == "play":
                self.start_game()
            elif action == "help":
                self.open_help()
            elif action == "quit":
                self.running = False
            elif action == "tick":
                self.sounds.play("tick")

    def _help_event(self, event):
        closing_keys = (pygame.K_ESCAPE, pygame.K_h, pygame.K_RETURN, pygame.K_SPACE)
        if (event.type == pygame.KEYDOWN and event.key in closing_keys) or \
                (event.type == pygame.MOUSEBUTTONDOWN and event.button == 1):
            self.close_help()

    def _match_event(self, event):
        human_placing = self.state == PLACING and not self.placer.is_cpu
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.to_title()
            elif event.key == pygame.K_h:
                self.open_help()
            elif event.key == pygame.K_r:
                self.new_match()
            elif event.key == pygame.K_SPACE and human_placing:
                self.finish_placing(moved=False)          # SPACE = leave it there

        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.state == GAME_OVER:
                self.new_match()
            elif self.state == OPENING_RESULT:
                self.finish_opening()
            elif human_placing:
                self.try_place(event.pos)
            # only the CURRENT player's dulu can be picked up (not the CPU's)
            elif (self.state in TAKING_SHOT and not self.player.is_cpu
                  and self.player.dulu.contains_point(event.pos)):
                self.dragging = True

        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 3:
            if human_placing:                             # right-click = leave it
                self.finish_placing(moved=False)

        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1 and self.dragging:
            self.dragging = False
            self.release_shot(V(event.pos) - self.player.dulu.pos)

    # ======================================================================
    # Update, draw, loop
    # ======================================================================
    def update(self, dt):
        self.time += dt
        if self.state == FLYING:
            if self.player.dulu.update_flight(dt):      # just landed
                self.sounds.play("land")
                self.fx.burst(self.player.dulu.pos, colors.DUST, count=14, speed=110,
                              size=3, life=0.6)
                self.state = ROLLING
        elif self.state == ROLLING:
            # small fixed steps so a fast dulu cannot pass through the other
            steps = max(1, round(dt / settings.PHYSICS_STEP))
            for _ in range(steps):
                self.physics_step(dt / steps)
            if self.all_stopped():
                if self.opening:
                    self.end_of_throw()
                else:
                    self.end_of_flick()

        if self.state not in MENU_STATES:
            self.update_cpu(dt)
        self._update_looks(dt)

    def _update_looks(self, dt):
        """Things that only change how the game looks (never how it plays)."""
        for d in self.dulus:
            d.flash = max(0.0, d.flash - dt)
            d.hidden = self.hiding_dip(d) is not None
            # fading trail behind a fast seed
            if d.is_moving() and d.vel.length() > 120 and not d.in_hole:
                d.trail.append(V(d.pos))
            elif d.trail:
                d.trail.pop(0)
            del d.trail[:-8]
        for p in list(self.score_pulse):
            self.score_pulse[p] -= dt
            if self.score_pulse[p] <= 0:
                del self.score_pulse[p]
        if self.state != HELP:
            self.fx.update(dt)
        for p in self.popups:
            p.update(dt)
        self.popups = [p for p in self.popups if p.alive()]

    def draw(self):
        if self.state == TITLE:
            self.title_screen.draw(self.screen, self.fonts, self.field)
        elif self.state == HELP:
            draw_help(self.screen, self.fonts, self.field,
                      back_to_match=self.help_return != TITLE)
        else:
            self.renderer.draw_match()
        pygame.display.flip()

    def run(self):
        while self.running:
            dt = min(self.clock.tick(settings.FPS) / 1000, 0.05)
            self.handle_events()
            self.update(dt)
            self.draw()
        pygame.quit()
