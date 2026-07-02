# EmuDecky 1.0.9

You can use this Decky Loader plugin to check EmuDeck's hotkeys, manage EmuDeck Quick Settings, update your emulators and more

## Install from URL (this fork)

This is a fork of the [official EmuDecky plugin](https://github.com/EmuDeck/EmuDecky) with a few
reliability fixes. To install it on your Steam Deck:

1. Open the Decky menu (the plug icon in the Quick Access menu).
2. Go to the Decky **Settings** ⚙️ → **Developer** and enable "Install from URL"
   (or use the "Install Plugin from URL" option if already shown).
3. Paste the URL to the release zip, e.g. the `EmuDecky.zip` asset from this
   fork's [latest release](https://github.com/kmatzen/EmuDecky/releases/latest).

### What's different in this fork

- Fixed the launch helper's 500&nbsp;ms settle delay, which was a no-op
  (`await setTimeout(...)` never actually waited) and could race Steam when
  launching CloudSync / Import / Update shortcuts.
- Hardened the backend `getSettings` so a missing or partial `settings.json`
  no longer blanks the whole plugin panel; the UI now renders with sane
  defaults on a fresh install.
- Frontend now guards against a null/unparseable settings payload instead of
  throwing and getting stuck on the loading spinner.
- Reduced the CloudSync status poll from every 2&nbsp;s to every 5&nbsp;s to cut
  background subprocess spawns (battery/CPU).
- Removed a stray leftover debug script (`py.py`).

# Shout outs

- https://github.com/Fisch03/SDH-QuickLaunch -> For their code to launch custom shorcuts
