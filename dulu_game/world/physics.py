"""
physics.py - what happens when two dulus touch.

Both seeds are treated as equal-mass circles. When they overlap:
  1. Separate them so they no longer overlap.
  2. Find the "line of centres" (normal) between them.
  3. Swap the part of their velocities that lies along that line,
     losing a little energy (DULU_RESTITUTION).

Head-on: the shooter nearly stops and the target shoots forward.
Glancing: both seeds move off at an angle - just like marbles.

slow_down() is the shared "extra friction" used by the hole's lip, the
soft ground in dips and the rough strip along the line.
"""
from dulu_game import settings


def slow_down(dulu, amount):
    """Take 'amount' (px/s) off the dulu's speed, stopping it at zero."""
    new_speed = dulu.vel.length() - amount
    if new_speed > 0:
        dulu.vel.scale_to_length(new_speed)
    else:
        dulu.stop()


def resolve_collision(a, b):
    """
    Bounce dulu a and dulu b off each other if they touch.
    Returns True if this was a real hit (the seeds were moving together),
    so the game can count it and show feedback.
    """
    offset = b.pos - a.pos
    distance = offset.length()
    min_distance = a.radius + b.radius
    if distance >= min_distance or distance == 0:
        return False

    normal = offset / distance                  # unit vector a -> b

    # 1. push apart: each moves half of the overlap
    overlap = min_distance - distance
    a.pos -= normal * (overlap / 2)
    b.pos += normal * (overlap / 2)

    # 2. how fast are they closing along the line of centres?
    closing_speed = (a.vel - b.vel).dot(normal)
    if closing_speed <= 0:
        return False                            # already moving apart

    # 3. equal-mass impulse
    impulse = (1 + settings.DULU_RESTITUTION) * closing_speed / 2
    a.vel -= normal * impulse
    b.vel += normal * impulse
    return True
