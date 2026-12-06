# KJK Movie Duels Mod

This mod brings Movie Duels to [KJK](https://github.com/kjk-engine/kjk), the fan engine made by reclaimterrain. KJK plays the worlds of Star Wars: Knights of the Old Republic with the movement and lightsaber combat of Star Wars Jedi Knight: Jedi Academy. This mod is built on KJK and would not exist without it. The mod adds Movie Duels' lightsaber creation, fighting stances, player models and Force powers. It works in the KOTOR 1 and the KOTOR 2 campaign.

No game files come with this mod. It reads KOTOR, Jedi Academy and Movie Duels from your own installs and never changes them.

![Your character as Luke Skywalker and Juhani as Darth Revan in Taris' Upper City](screenshots/taris-party.jpg)

## Download

Download [KJK-Movie-Duels-Mod.zip](https://github.com/philippberk3l-ops/kjk-movie-duels-mod/releases/latest/download/KJK-Movie-Duels-Mod.zip) (48 MB) from the [latest release](https://github.com/philippberk3l-ops/kjk-movie-duels-mod/releases/latest). Unpack it and run `Install.bat`. On the Steam Deck and Linux, run `bash install.sh` instead. The `README.txt` inside the zip explains every step.

Version 2.6 is built on KJK v0.25.0-rc.1 and on the fixes KJK made after it, up to 6 December 2026. Saves made with versions 2.0 to 2.5 load in version 2.6. The first version, built on KJK v0.17.0, is still on its [own release page](https://github.com/philippberk3l-ops/kjk-movie-duels-mod/releases/tag/v1.0).

### New in version 2.6

- Lightsaber Creation has a new Blade tab. It offers the 12 blade styles of Movie Duels' Lightsaber Creation, from Jedi Academy's and the films' blades to The Clone Wars and Maul. Each style draws the blade with Movie Duels' own glow and core for that style.
- The Colour tab has three sliders for red, green and blue. They mix any blade colour, as Movie Duels' RGB sliders do.
- A character drawn as a Jedi Academy or Movie Duels model speaks with that character's own voice from Movie Duels. This is true for your own character and for every companion drawn as such a model. The character shouts a battle cry as a fight begins, grunts as it attacks, and cries out when it is hurt. It also says a line when you select it, after a kill and when it dies.
- Press O to have your own character taunt. The character says one of its taunts and plays Jedi Academy's taunt animation.
- The mod no longer replaces the official KJK. It installs into a folder of its own and keeps its saves and settings in a folder of its own. The first time version 2.6 starts, it copies your saves and settings from the official KJK's folder, so you keep your progress.
- The mod works with the kjk launcher. The installer adds the mod to the launcher's list of versions, and the launcher's Play button then starts the mod.
- The mod includes everything KJK adds up to v0.25.0-rc.1. Among other things, robes and capes move with physics, FSR 3.1 upscaling works on every system, and companions holster their weapons out of a fight.

### Fixed in version 2.6

- Choosing a hilt, a blade colour or a blade style in Lightsaber Creation now changes the lightsaber the character holds. Before, it put a single lightsaber into the character's hands, even when the character held two lightsabers or a double-bladed lightsaber.
- Many of Jedi Academy's own voice lines were silent. 221 voice files of 36 characters were read as empty sounds. Among these characters are Boba Fett, Kyle Katarn, Tavion, Shaak Ti and Aayla Secura. These lines now play.

The [version 2.6 release page](https://github.com/philippberk3l-ops/kjk-movie-duels-mod/releases/tag/v2.6) describes every change. What versions 2.0 to 2.5 added is described on their own [release pages](https://github.com/philippberk3l-ops/kjk-movie-duels-mod/releases).

### The installer is open too

The installer scripts in the zip are in this repository, byte for byte, so you can read them before you run anything: [`installer/`](installer). `Install.bat` only starts [`install.ps1`](installer/install.ps1) with PowerShell. That script looks for your games through Steam's and GOG's usual registry entries, and only reads them. It then copies `kjk.exe` and the readme into `%LOCALAPPDATA%\Programs\KJK-Movie-Duels`, a folder of its own, and makes a desktop and a Start menu shortcut. If you have opened the kjk launcher at least once, it also puts a copy of `kjk.exe` in the launcher's versions folder, so that the launcher lists the mod. If versions 2.0 to 2.5 of the mod are in the official KJK's folder, it takes them out and puts back the `kjk.exe` they replaced. It downloads nothing, changes no game files and needs no administrator rights. On the Steam Deck and Linux, [`install.sh`](installer/install.sh) does the same, except that it does not add the mod to the kjk launcher.

### Manual installation, without any script

You do not need the installer. KJK runs from any folder.

On Windows:

1. Unpack the zip into a folder of your choice, for example `C:\Games\KJK Movie Duels`.
2. Double-click `kjk.exe` in that folder.
3. On its first start, KJK's setup finds KOTOR, KOTOR 2, Jedi Academy and Movie Duels by itself. If a game is somewhere it does not look, the setup asks you to choose the game's folder.
4. For a shortcut, right-click `kjk.exe` and choose "Send to", then "Desktop (create shortcut)".

To remove the mod, delete that folder. The mod keeps your saves and settings in `%APPDATA%\kjk-movie-duels`, so a newer version finds them again.

On the Steam Deck or Linux:

1. In Desktop Mode, unpack the zip, for example into your Downloads folder.
2. In Steam, choose Games, then "Add a Non-Steam Game to My Library". Choose Browse and pick `kjk.exe` in the unpacked folder.
3. Open the new entry's Properties, then Compatibility. Tick "Force the use of a specific Steam Play compatibility tool" and choose Proton Experimental or the newest Proton.
4. Start it. On its first start, KJK's setup asks where your games are. Under Proton, your Linux folders are on drive Z, for example `Z:\home\deck\.local\share\Steam\steamapps\common\Jedi Academy`.

`kjk.exe` is not digitally signed, so Windows may show "Windows protected your PC" the first time. Choose "More info", then "Run anyway".

### If you already play KJK

This mod comes with its own complete `kjk.exe`, so you do not need KJK installed. The mod is based on KJK v0.25.0-rc.1, with the fixes KJK made after it up to 6 December 2026. Saves made with KJK v0.24.0, v0.24.1 and v0.25.0-rc.1 load in the mod. The mod adds to the save format, so its own saves cannot be opened by KJK itself. Saves made with a newer KJK may use a newer format that the mod cannot open.

The mod and the official KJK are kept apart. The mod is installed in `%LOCALAPPDATA%\Programs\KJK-Movie-Duels`, and it keeps its saves and settings in `%APPDATA%\kjk-movie-duels`. The official KJK keeps its own in `%APPDATA%\kjk`. The mod never loads or changes the official KJK's saves, and the official KJK never sees the mod's saves.

The first time version 2.6 starts, it copies your saves and settings from `%APPDATA%\kjk` into its own folder. So you keep your progress from earlier versions of the mod, and KJK's setup does not ask for your game folders again. Before a new version of the mod first starts, the mod backs up its own saves into `%APPDATA%\kjk-movie-duels\save-backups`.

Versions 2.0 to 2.5 were installed into the official KJK's folder, and kept the `kjk.exe` they replaced as `kjk.exe.before-lightsaber-mod`. The installer of version 2.6 takes the earlier version out of that folder and puts that `kjk.exe` back.

**Saves made with version 1.0 of this mod do not load in version 2.0 or later.** Version 1.0 was built on KJK v0.17.0, and KJK v0.22.0 cannot read that save format. To finish a game you started with version 1.0, keep playing it with [version 1.0](https://github.com/philippberk3l-ops/kjk-movie-duels-mod/releases/tag/v1.0).

The mod includes everything KJK v0.25.0-rc.1 has, and KJK's fixes after it up to 6 December 2026. It does not include what KJK adds after that. See [KJK's releases](https://github.com/kjk-engine/kjk/releases) for those.

### The kjk launcher

The [kjk launcher](https://github.com/kjk-engine/kjk-launcher/releases/latest) is an optional program, downloaded on its own. It installs the official KJK and keeps it up to date. The launcher downloads only the official KJK releases, and they do not include the mod. So the mod's installer adds the mod to the launcher itself.

If you have opened the launcher at least once, the installer puts the mod in the launcher's list of versions as version 0.25.0-movie-duels.2.6. Select that version on the launcher's Versions page, and the Play button starts the mod. If the launcher was open while you installed the mod, close it and open it again. The mod's uninstaller removes it from the list again. On the Steam Deck and Linux, `install.sh` does not add the mod to the launcher.

The launcher cannot update the mod. To get a new version of the mod, download it and run its installer. The "KJK Lightsaber Mod" shortcut still starts the mod, with or without the launcher.

## What you need

- Windows 10 or 11, 64-bit, or a Steam Deck or Linux PC with Steam's Proton.
- On Windows, the Microsoft Visual C++ Redistributable for Visual Studio 2015 to 2022 (x64). Movie Duels needs it too, so if Movie Duels runs, you already have it. If KJK reports that `VCRUNTIME140.dll` is missing, install it from [Microsoft](https://aka.ms/vs/17/release/vc_redist.x64.exe). Proton on the Steam Deck and on Linux already includes it.
- Star Wars: Knights of the Old Republic II. KJK draws its menus and the Lightsaber Creation screen from it.
- Star Wars Jedi Knight: Jedi Academy. KJK takes its movement, lightsaber combat and the Force from it.
- Movie Duels, installed into Jedi Academy's `GameData\MD` folder.
- Star Wars: Knights of the Old Republic, to play the KOTOR 1 campaign.

## What the mod adds

### Lightsaber Creation

A screen in the style of Movie Duels' Lightsaber Creation menu lets each party member forge their own lightsaber. A character can take any Movie Duels hilt, one of 13 blade colours or a colour of its own, a Movie Duels blade style, and a Movie Duels fighting style for each of five stance slots. The slots are the fast, medium and strong styles, two lightsabers, and a double-bladed lightsaber. Each companion keeps their own hilts, colours and stances. A preview shows the hilt with its blade lit before you choose it.

Movie Duels' melee weapons (daggers, vibroswords, batons and staffs) are drawn as the weapon alone, with no lightsaber blade, no ignition and no saber hum. They play their own Movie Duels sounds for drawing, swinging, blocking and hitting. The electrostaff, the Magna Guard staff and the purge weapons show no blade either. Their lightning shows only while the weapon is switched on. Then it glows and runs along the weapon, the weapon crackles with Movie Duels' electric effect, and it lights its surroundings in its colour. A melee weapon that is put away is carried as KOTOR's melee weapons are. A staff with two ends lies across the middle of the back, and any other melee weapon is carried over the shoulder. Shields and the Arc-Shiv gauntlets hang on the wrist, not in the hand, as Movie Duels hangs them.

Black is one of the blade colours. A black blade is drawn dark, as Movie Duels draws the Darksaber. The Colour tab also has three sliders under the preview, for red, green and blue. They mix any blade colour, as Movie Duels' RGB sliders do. The blade colour does not change any sound.

The Blade tab offers the 12 blade styles of Movie Duels' Lightsaber Creation. They are Jedi Academy, The Phantom Menace, Attack of the Clones, Revenge of the Sith, A New Hope, The Empire Strikes Back, Return of the Jedi, The Force Awakens, Unstable (Kylo Ren), Rebels, The Clone Wars and Maul. Each style draws the blade with Movie Duels' own glow and core for that style, at the sizes Movie Duels gives them. Rebels, The Clone Wars and Maul also leave Movie Duels' own trail for each of the three styles in a swing. Each kind of lightsaber keeps its own blade style, and each party member keeps their own.

### Lightsaber sounds

Every Movie Duels hilt sounds exactly as it does in Movie Duels. The Jedi hilts have their own ignitions, most Sith hilts have Movie Duels' classic Sith sound, and characters such as the Inquisitors, Savage Opress and the Darksaber have their own sounds.

Lightsaber Creation's Sounds tab lets you give your hilt other sounds. The list offers the hilt's own sounds, Movie Duels' classic Sith sounds, Jedi Academy's classic sounds, and the sounds of more than 60 Movie Duels characters. Only characters that Movie Duels gives sounds of their own are listed. You can change the ignition, the hum, the swings and the power-off all at once, or each part on its own. Each party member keeps their own sounds.

![Lightsaber Creation's Hilt tab](screenshots/lightsaber-creation-hilt.jpg)

![Lightsaber Creation's Stance tab, with Galen Marek's stance chosen](screenshots/lightsaber-creation-stance.jpg)

![Lightsaber Creation's Colour tab](screenshots/lightsaber-creation-colour.jpg)

### Stances

New games start with KJK's Advanced combat rules, as Movie Duels fights. Under these rules a stance brings all of its own animations: its standing guard, its held block, its parries and its guard while walking. The stance chosen for the style a character fights in is the one it uses, and it changes when the character changes style. Jedi Academy's rules can still be chosen in the options. Under those, only the standing pose follows the stance, and blocks and parries are Jedi Academy's own. A game keeps the combat rules it started with.

The mod offers 21 Movie Duels lightsaber stances. Among them are Darth Vader, Luke Skywalker, Obi-Wan Kenobi, Count Dooku, Darth Maul, Yoda, Mace Windu, Kylo Ren, Rey, Cal Kestis, Galen Marek and General Grievous. Only lightsaber fighters' stances are offered, so the droids' stances are left out. A character blends from one stance into the next over about a quarter of a second. A character also turns their wrist so that the blade does not pass through their own body.

A character drawn as a Movie Duels model fights in that model's own stance when no stance was chosen for it. A Yoda-type model fights in Yoda's stance, for example. A stance chosen in Lightsaber Creation always wins over the model's own.

A character drawn as one of Galen Marek's models fights with his own animations, as in Movie Duels. Choosing the Galen Marek stance does the same for your own character.

In a fight, a box beside your portrait shows the saber style in use while you hold a lightsaber.

### Player models

The Player model page draws your own character or any companion as another model. You can choose one of the campaign's player faces, or any character of Movie Duels' character select, era by era. A companion keeps their model through area changes and saves. Armour and helmets are drawn solid, as in Movie Duels. A Movie Duels character holds KOTOR's blasters as Jedi Academy's own characters hold theirs, with the barrel along the forearm.

A character drawn as General Grievous' four-armed model ("General Grievous (4-sabers)") fights with four lightsabers, as in Movie Duels. With two lightsabers equipped, each hand holds one of his two-bladed hilts, so all four blades light, green and blue. Only the two lower blades hit in a fight. The upper two are drawn only.

![The Player model page with Luke Skywalker chosen](screenshots/player-models.jpg)

### Voices and taunts

A character drawn as a Jedi Academy or Movie Duels model speaks with that character's own voice from Movie Duels. This is true for your own character and for every companion you draw as such a model.

- As the character goes into a fight, it shouts one of that character's battle cries.
- In a fight, the character grunts as it attacks. It cries out in pain every time it is hurt, as characters do in Jedi Academy.
- When you select a companion, for example with Tab, the companion says one of that character's combat lines.
- When a poison takes hold of the character, it chokes.
- When the character dies, it says one of that character's death lines.
- When the character kills an enemy, it says one of that character's victory lines, one time in two.

Many Movie Duels characters lack some kinds of line. Such a character says a similar line instead, most often one of its taunts. A model whose Movie Duels character has no voice lines at all keeps its KOTOR voice.

Press O to have your own character taunt. The character says one of that character's taunts and plays Jedi Academy's taunt animation. A character with two lightsabers or a double-bladed lightsaber plays that weapon's own taunt. Any other character holds out a hand, beckoning the enemy on. The character must stand still on the ground, and moving, jumping, attacking or blocking ends the taunt at once. You can change the key in the key mapping options.

![Kreia drawn as Darth Revan, fighting Sith troopers in KOTOR 2](screenshots/kotor2-kreia-as-revan.jpg)

![Jango Fett and Boba Fett as Movie Duels player models](screenshots/jango-and-boba-fett.jpg)

### Force powers

Eight Movie Duels Force powers join the game. They are Force Blast, Force Repulse, Force Destruction, Electric Judgment, Force Projection, Deadly Sight, Force Grasp and Force Sense. They sit on KJK's own power wheel, after KOTOR's powers. Hold F, or RB on a gamepad, to open the wheel, point at a power and let go of the key to use it. A power can also be put on the action bar.

A character can use a Movie Duels power once they know the KOTOR power it needs. Force Blast needs Force Push, and Force Repulse needs Force Whirlwind. Force Destruction needs Force Lightning, and Electric Judgment needs Shock. Deadly Sight and Force Grasp need the first power of the Force Grip line. Force Projection needs the first mind power, and Force Sense needs Force Sight. A power costs the Force points of the KOTOR power it needs, and its rank is the highest rank the character knows in that power's line. Each power's description on the wheel says how much damage it deals at each rank.

Companions cast these powers in fights too, about half the times they choose a power.

## Steam Deck and Linux

The mod installs and runs on the Steam Deck and on Linux, through Steam's Proton. Windows' `Install.bat` cannot run inside a Proton prefix, so the zip also has a Linux installer, `install.sh`.

1. Switch the Steam Deck to Desktop Mode and unpack the zip.
2. Open the folder in the file manager, right-click an empty spot and choose "Open Terminal Here".
3. Type `bash install.sh` and press Enter. The installer finds KOTOR, KOTOR 2, Jedi Academy and Movie Duels in every Steam library, including one on a microSD card.
4. In Steam, add `kjk.exe` from the installed folder as a non-Steam game. In its Properties, under Compatibility, force Proton Experimental or the newest Proton.
5. Start it from your library. It then shows in Game Mode too.

On the first start, KJK asks where your games are. Under Proton, your Linux folders are on drive Z, and the installer prints the exact folders to choose. To uninstall, run `bash install.sh --uninstall` in the unpacked folder.

## Credits

### Star Wars: Movie Duels

Everything this mod shows from Movie Duels was made by the people below. That covers the lightsaber hilts, the blades, the fighting stances and their animations, the player models, the sounds and the Force power effects. This mod reads their files from your own Movie Duels install and ships none of them. Please download [Star Wars: Movie Duels](https://www.moddb.com/mods/movie-duels) from its makers, and thank them for it.

Movie Duels is made by the Movie Duels Team, and was first created by Wector. The development team, as Movie Duels' own readme lists it:

| Member | Role |
|---|---|
| Mike7704 | Leader, coder, menus, scripter |
| Chloe | Texture artist |
| GP | Mapper, texture artist |
| Grimbord | Modeller |
| Jace Solaris | Coder |
| LangZ | Sound editor |
| Lwkill | Mapper, scripter |
| MasterJin | Mapper |
| Mikcz | Mapper, modeller |
| RealygirlLP | Translator (German) |
| Tompa9 | Modeller, scripter, translator (Czech) |
| Valzhar | Coder |
| WC3 Tutorial | Animator |
| Yeyo JK | Texture artist |
| Zinney | Beta tester |

Movie Duels also brings together the work of many artists of the Jedi Academy community. The lightsaber hilt collection is by Plasma. The blades come from the SFX Sabers packs by Kalamaray, Scarlett and Razor Ace, the Movie Battles II team and Zinney. The player models are by many modellers, among them HapSlash, DT85, Scerendo, Tompa9, Grimbord, MIKCZ and AshuraDX. Each model, hilt and effect is credited to its authors in Movie Duels' `ReadMe\ReadMe_Credits.txt`, in your Movie Duels folder.

### The games

KJK plays these games from the copies you own:

- Star Wars: Knights of the Old Republic, by BioWare and LucasArts.
- Star Wars: Knights of the Old Republic II: The Sith Lords, by Obsidian Entertainment and LucasArts.
- Star Wars Jedi Knight: Jedi Academy, by Raven Software and LucasArts.

### KJK

[KJK](https://github.com/kjk-engine/kjk) is made by **reclaimterrain**, who created it and wrote nearly all of it, with contributions from **Superd22**. KJK is what makes this mod possible. It is a complete fan engine that plays KOTOR, KOTOR II and Jedi Academy from your own copies, with KOTOR's worlds, story and menus and Jedi Academy's movement and lightsaber combat. Its co-op and its save system come from KJK too.

This mod is built on KJK v0.25.0-rc.1, with Movie Duels' features added on top. Thank you to reclaimterrain for KJK and for releasing it under the MIT License, which lets mods like this one be shared. For KJK itself, its newest versions and its own features, see [KJK's releases](https://github.com/kjk-engine/kjk/releases). This mod is not an official KJK release, and its bugs are not KJK's. Please report problems with the mod here, not to KJK.

To understand how the original engines behave, KJK's authors read the open-source projects [OpenJK](https://github.com/JACoders/OpenJK), [reone](https://github.com/seedhartha/reone) and [xoreos](https://github.com/xoreos/xoreos). No code from them is included. `NOTICE.txt` says more.

## Licence

KJK is under the MIT License. See `LICENSE.txt` and `NOTICE.txt`. Star Wars, Knights of the Old Republic and Jedi Academy are trademarks of their respective owners. This mod is not affiliated with or endorsed by them.
