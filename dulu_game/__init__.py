"""
Dulu - a digital adaptation of the traditional Ugandan children's game.

The code is organised in layers; each layer only uses the ones below it:

    game.py           the Game class: window, game loop, input, match flow
    states.py         the game's states (screens and match phases)
    options.py        choices made on the start screen

    presentation/     everything the player sees and hears; never changes play
        renderer.py       draws a match (field, seeds, aiming, scores)
        title_screen.py   start screen       help_screen.py   how to play
        game_over_screen.py  winner + match stats
        background.py     paints the ground   effects.py  particles, popups
        sound.py          sound effects made in code   ui.py  buttons, fonts, text

    logic/            the rules of Dulu and the decisions players make
        rules.py          scoring, turns, who starts (no pygame at all)
        player.py         a player's score, gap status and match stats
        ai.py             the computer opponent

    world/            the physical things on the ground
        dulu.py           a seed: flicking, throwing, rolling
        hole.py           the center gap     terrain.py   dips, bumps, rough edge
        grounds.py        the named grounds  physics.py   seed-on-seed collisions

    settings.py       every tuning number    colors.py    every colour
    resources.py      finds image files (also inside the packaged .exe)
"""
