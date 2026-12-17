# The Dungeon Lurks
> Update Categories: **QoL**, **Bosses**, Balancing, Combat, Sound

## Major Additions (8)
* Added 7 new bosses: The Rogue, The Game Master, The Rubble, The Singe, The Tide, The Tempest, and The Elemental Titan
* Added Custom Mode to allow you to choose what order you fight bosses
* Added a settings menu
* Added keybind changing
* Added sound effects for your Shot, Super, Ult, Dodge, and Taking Damage
* Added a background music track
* Added a Class System
* Added a Built-in Mod System (WIP)

## Minor Additions (15)
* Added a split functionality to the bouncing projectile
* Added a Recovery upgrade that controls how much you heal between fights, rather than the flat 20%
* Added a Vampirism upgrade that gives a chance for your projectiles to drain HP
* Added a Final Stand upgrade that triggers a burst when falling on >1 hp and recovering yourself to 5hp, also granting invulnerability. It uses up your ult.
* Added Icon and Text Button classes
* Added an Assets folder (with an image and audio folder inside), and a Setting Icon
* Added evasion particles for when you dodge with the evasion skill
* Added a termination_time variable to homing projectiles so their lifespan can be controlled
* Added a shrink function to the player that halves their size for a duration
* Bosses have visual indicators of invulnerability
* The Bossbar Resizes to the screen
* Added a Game Over and Treasure screen
* Added a Score
* Game automatically saves when upgrading or gaining money
* You cannot access the randomiser or custom mode until you've beat the game

## Code Additions (4)
> These are not relevant to gameplay, just QoL features or general changes for me and/or the code
* Added a dex() function that does the range(len(iterable)) stuff in one function
* Re-added the wrap_text() function
* Changed the name of main_group to fight_group
* Added a zigzag function that creates configurable number zigzags (e.g. 1, 2, 3, 4, 5, 4, 3, 2, 1)

## General Changes (3)
* Finally finished full functionality for upgrade hotkeys
* Homing Projectiles now turn to face the correct direction
* Removed the "Game Over" print statement

## Balancing Changes (4)
* Made the player's ULT once per run
* Changed the Solemn Defender's diagonal burst hp threshold 25 rather than 20 (I dunno if that makes sense :p)
* The Illusioner's Mechanics have been completely overhauled. Fight to find out.
* Changed some of the Warper's Screen Presets, and slightly overhauled the fight. Fight to find out.

## Bug Fixes (3)
* Player's Health is at max at the start of a fight
* Homing Projectiles now have the Destructive attribute
* Screen resizes to normal size when dying to the Warper

## Known Bugs (0)