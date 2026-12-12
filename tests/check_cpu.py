"""
tests/check_cpu.py - The computer opponent: taking its turns, its decisions, its difficulty levels.

Run all tests with:  python tests/run_tests.py
"""
# harness first: it sets up a window-less pygame
from harness import V, pr, check, section, press, throw_at, run_until
from dulu_game import settings
from dulu_game.game import Game
from dulu_game.states import TITLE, OPENING, FLYING, OPENING_RESULT, AIMING, ROLLING, PLACING

section("Computer opponent")
g = Game()
press(g, g.title_screen.mode_buttons[True].rect.center)
check("Choosing 'vs Computer' on the start screen", g.options.vs_computer)
press(g, g.title_screen.buttons["play"].rect.center)
check("In a match against the computer, P2 is called CPU",
      g.players[1].name == "CPU" and g.players[1].is_cpu and not g.players[0].is_cpu)
throw_at(g, g.hole.pos, 0.55)                       # P1 (human) throws
run_until(g, [OPENING])
check("After P1's opening throw it is the CPU's turn", g.current == 1 and g.state == OPENING)
press(g, g.players[1].dulu.pos)
check("The human cannot pick up the CPU's dulu", not g.dragging)
run_until(g, [OPENING_RESULT], 60 * 10)
check("The CPU makes its opening throw by itself", g.state == OPENING_RESULT)
g.finish_opening()
g.current, g.state = 1, AIMING                   # give the CPU a normal turn
before = V(g.players[1].dulu.pos)
for _ in range(int(60 * (settings.CPU_THINK_TIME + 0.2))):
    g.update(1 / 60)
check("While thinking, the CPU shows its aim", g.cpu_plan is not None and g.players[1].dulu.pos == before)
run_until(g, [ROLLING, FLYING], 60 * 5)
check("Then the CPU flicks by itself", g.state == ROLLING)

g.new_match()
g.opening, g.state, g.current = False, AIMING, 1
cpu, human = g.players[1], g.players[0]
cpu.has_entered_gap, cpu.can_score_hole = False, True
check("CPU that has not been in the gap goes for the gap", g.cpu.choose_goal(g) == "gap")
cpu.has_entered_gap, cpu.can_score_hole = True, False
check("CPU whose gap is locked goes for a hit", g.cpu.choose_goal(g) == "hit")
cpu.dulu.pos.update(pr.right - 120, pr.centery)
human.dulu.pos.update(pr.left + 200, pr.centery)
cpu.can_score_hole = True
saved_err = (settings.CPU_AIM_ERROR, settings.CPU_POWER_ERROR)
settings.CPU_AIM_ERROR, settings.CPU_POWER_ERROR = 0, 0
safe = True
for target_x in (pr.right - 60, pr.left + 60):       # opponent near either edge
    human.dulu.pos.update(target_x, pr.centery + 30)
    for goal_gap in (True, False):
        cpu.has_entered_gap, cpu.can_score_hole = True, goal_gap
        dg = g.cpu.plan_flick(g)
        speed = dg.length() / settings.MAX_DRAG * settings.MAX_FLICK_SPEED
        stop = cpu.dulu.pos + (-dg.normalize()) * speed ** 2 / (2 * settings.GROUND_FRICTION)
        safe = safe and pr.collidepoint(stop)
settings.CPU_AIM_ERROR, settings.CPU_POWER_ERROR = saved_err
check("Without its mistakes, the CPU never plans a flick that would roll itself out", safe)
human.dulu.pos.update(pr.left + 200, pr.centery)
g.placer, g.state, g.must_place = cpu, PLACING, True
spot = g.cpu.plan_placement(g)
check("CPU chooses a valid place to move its dulu", spot is not None and g.valid_placement(spot))
old_spot = V(cpu.dulu.pos)
for _ in range(int(60 * (settings.CPU_THINK_TIME + 0.2))):
    g.update(1 / 60)
check("...and moves it to a valid spot by itself",
      g.state == AIMING and cpu.dulu.pos != old_spot and not cpu.dulu.is_out(pr))


section("Computer difficulty (Milestone 11)")
g = Game()
g.state = TITLE
press(g, g.title_screen.level_buttons["Hard"].rect.center)
check("Difficulty can't be changed in a two-player game", g.options.cpu_level == settings.CPU_DEFAULT_LEVEL)
press(g, g.title_screen.mode_buttons[True].rect.center)
press(g, g.title_screen.level_buttons["Hard"].rect.center)
check("vs Computer: choosing 'Hard' on the start screen", g.options.cpu_level == "Hard")
press(g, g.title_screen.buttons["play"].rect.center)
check("...and the CPU plays at that level", g.cpu.level == "Hard")
errs = []
for lv in ("Easy", "Normal", "Hard"):
    g.cpu.level = lv
    errs.append((g.cpu.aim_error, g.cpu.power_error))
check("Normal uses the tuned errors from settings.py",
      errs[1] == (settings.CPU_AIM_ERROR, settings.CPU_POWER_ERROR))
check("Easy makes bigger mistakes than Normal, Hard smaller ones",
      errs[0][0] > errs[1][0] > errs[2][0] and errs[0][1] > errs[1][1] > errs[2][1])
