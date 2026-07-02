import os, json, platform
import subprocess
import re
from glob import glob
import decky_plugin
from pathlib import Path
from types import SimpleNamespace

def log(txt):
    decky_plugin.logger.info(txt)

def warn(txt):
    decky_plugin.logger.warn(txt)


def error(txt):
    decky_plugin.logger.error(txt)

# Directorio de configuración del plugin
confdir = os.environ["DECKY_PLUGIN_SETTINGS_DIR"]

system = platform.system().lower()  # 'linux', 'darwin', 'windows'
home = Path.home()
emudeck_backend = home / ".config/EmuDeck/backend"
emudeck_folder = home / ".config/EmuDeck"
emudeck_logs = home / ".config/EmuDeck/logs/"
temp_dir=home/"Downloads"
app_folder=home/"Applications"
emus_folder=app_folder
esde_folder=app_folder
pegasus_folder=app_folder

if system.startswith("win"):
    appdata_roaming = Path(os.environ.get("APPDATA"))
    emudeck_backend = Path(os.path.expandvars(appdata_roaming / "EmuDeck/backend"))
    emudeck_folder = Path(os.path.expandvars(appdata_roaming / "EmuDeck"))
    emudeck_logs =  Path(os.path.expandvars(appdata_roaming / "EmuDeck/logs"))
    emudeck_temp = Path(os.path.expandvars(appdata_roaming / "EmuDeck/temp"))
    app_folder=Path(os.path.expandvars(emudeck_folder / "Emulators"))
    emus_folder=Path(os.path.expandvars(app_folder))
    esde_folder=Path(os.path.expandvars(emudeck_folder / "EmulationStation-DE"))
    pegasus_folder=Path(os.path.expandvars(emudeck_folder / "Pegasus"))

class Plugin:

    async def emudeck(self, command):

        if os.name == 'nt':
            bash_command = f"python {emudeck_backend}/api.py {command}"
        else:
            bash_command = f"python3 {emudeck_backend}/api.py {command}"

        log(bash_command)

        result = subprocess.run(bash_command, shell=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)

        cleaned_stdout = result.stdout.strip()

        os.makedirs(emudeck_logs, exist_ok=True)

        # Escribir el resultado en un archivo de log
        log_file_path = os.path.join(emudeck_logs, 'decky.log')
        with open(log_file_path, 'w') as archivo:
            archivo.write("STDOUT:\n")
            archivo.write(result.stdout)
            archivo.write("\n\nSTDERR:\n")
            archivo.write(result.stderr)

        return cleaned_stdout

        # START QL
    async def get_id(self):
        with open(os.path.join(confdir, "scid.txt"), "r") as sc:
            id = sc.read()
            try:
                id = int(id)
                return id
            except ValueError:
                return -1

    async def set_id(self, id):
        with open(os.path.join(confdir, "scid.txt"), "w") as sc:
            sc.write(str(id))
    # END QL

    async def getSettings(self):

        if os.name == 'nt':
            bash_command = f"cd {appdata_roaming}/EmuDeck/backend/ && git rev-parse --abbrev-ref HEAD"
        else:
            bash_command = "cd $HOME/.config/EmuDeck/backend/ && git rev-parse --abbrev-ref HEAD"
        result = subprocess.run(bash_command, shell=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        branch = result.stdout.strip()

        json_configuration = SimpleNamespace()
        json_configuration.branch = branch
        json_configuration.systemOS = os.name

        json_settings_path = Path(emudeck_folder) / "settings.json"
        if not json_settings_path.exists():
            # No EmuDeck settings yet (e.g. fresh install). Return a valid,
            # fully-populated payload so the frontend can still render instead of
            # crashing on JSON.parse(undefined).
            warn(f"settings.json not found at {json_settings_path}")
            json_configuration.cloud_sync_status = False
            json_configuration.netPlay = False
            json_configuration.RABezels = False
            json_configuration.RAHandClassic2D = False
            json_configuration.RAHandClassic3D = False
            json_configuration.RAHandHeldShader = False
            json_configuration.RAautoSave = False
            json_configuration.arClassic3D = None
            json_configuration.arDolphin = None
            json_configuration.arSega = None
            json_configuration.arSnes = None
            json_configuration.toolsPath = None
            return json.dumps(json_configuration.__dict__, indent=4)

        try:
            with open(json_settings_path, encoding='utf-8') as jf:
                # Aquí json.load lee y va aplicando object_hook a cada dict
                settings = json.load(jf, object_hook=lambda d: SimpleNamespace(**d))
        except (json.JSONDecodeError, OSError) as e:
            error(f"Could not read settings.json: {e}")
            return None

        # Read every field defensively: a settings.json written by an older or
        # newer EmuDeck may be missing keys, and a single AttributeError here
        # used to blank the whole plugin panel.
        def get(obj, *keys, default=None):
            for key in keys:
                if obj is None or not hasattr(obj, key):
                    return default
                obj = getattr(obj, key)
            return obj

        installationPath = get(settings, "storagePath", default="")
        tools_path = Path(os.path.expandvars(installationPath + "/Emulation/tools"))

        json_configuration.cloud_sync_status = get(settings, "cloud_sync_status", default=False)
        json_configuration.netPlay = get(settings, "netPlay", default=False)
        json_configuration.RABezels = get(settings, "bezels", default=False)
        json_configuration.RAHandClassic2D = get(settings, "shaders", "classic", default=False)
        json_configuration.RAHandClassic3D = get(settings, "shaders", "classic3d", default=False)
        json_configuration.RAHandHeldShader = get(settings, "shaders", "handhelds", default=False)
        json_configuration.RAautoSave = get(settings, "autosave", default=False)
        json_configuration.arClassic3D = get(settings, "ar", "classic3d")
        json_configuration.arDolphin = get(settings, "ar", "dolphin")
        json_configuration.arSega = get(settings, "ar", "sega")
        json_configuration.arSnes = get(settings, "ar", "snes")
        json_configuration.toolsPath = str(tools_path)
        return json.dumps(json_configuration.__dict__, indent=4)

    async def _main(self):
        if os.name == 'nt':
            bash_command = f"cd {appdata_roaming}/EmuDeck/backend/ && git reset --hard && git pull"
        else:
            bash_command = "cd $HOME/.config/EmuDeck/backend/ && git reset --hard && git pull"
        result = subprocess.run(bash_command, shell=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        try:
            sc = open(os.path.join(confdir, "scid.txt"), "x")
            sc.close()
        except FileExistsError:
            pass

    async def _unload(self):
        pass

    async def _migration(self):
        decky_plugin.migrate_logs(os.path.join(decky_plugin.DECKY_USER_HOME,
                                               ".config", "decky-template", "template.log"))
        decky_plugin.migrate_settings(
            os.path.join(decky_plugin.DECKY_HOME, "settings", "template.json"),
            os.path.join(decky_plugin.DECKY_USER_HOME, ".config", "decky-template"))
        decky_plugin.migrate_runtime(
            os.path.join(decky_plugin.DECKY_HOME, "template"),
            os.path.join(decky_plugin.DECKY_USER_HOME, ".local", "share", "decky-template"))