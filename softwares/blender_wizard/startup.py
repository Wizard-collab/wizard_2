# coding: utf-8
# Author: Leo BRUNEL
# Contact: contact@leobrunel.com

# Python modules
import bpy
import sys
import os

pythonpath_env = os.getenv('PYTHONPATH')  # noqa
if pythonpath_env:  # noqa
    for path in pythonpath_env.split(os.pathsep):  # noqa
        if path not in sys.path:  # noqa
            sys.path.append(path)  # noqa

# Wizard modules
from blender_wizard import wizard_tools
from blender_wizard import wizard_menu
from blender_wizard import wizard_venv
import wizard_communicate

wizard_venv.ensure_venv()
try:
    wizard_venv.install_package("PySide6")
except Exception as e:
    print(f"Error occurred while installing PySide6: {e}")

wizard_menu.register()

version_id = os.getenv("wizard_version_id")
file = wizard_communicate.get_file(version_id)
if os.path.isfile(file):
    bpy.ops.wm.open_mainfile(filepath=file, load_ui=False)

wizard_tools.trigger_after_scene_openning_hook()
