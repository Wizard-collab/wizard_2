# coding: utf-8
# Author: Leo BRUNEL
# Contact: contact@leobrunel.com

# This file is part of Wizard

# MIT License

# Copyright (c) 2021 Leo brunel

# Permission is hereby granted, free of charge, to any person obtaining a copy
# of this software and associated documentation files (the "Software"), to deal
# in the Software without restriction, including without limitation the rights
# to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
# copies of the Software, and to permit persons to whom the Software is
# furnished to do so, subject to the following conditions:

# The above copyright notice and this permission notice shall be included in all
# copies or substantial portions of the Software.

# THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
# IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
# FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
# AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
# LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
# OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
# SOFTWARE.

# Python modules
import logging

# Wizard modules
from wizard.core import repository
from wizard.core import project
from wizard.core import db_utils
from wizard.core import environment
from wizard.vars import assets_vars
from wizard.vars import softwares_vars

logger = logging.getLogger(__name__)


def main():
    add_repository_settings_table()
    add_work_version_extension_to_work_envs()
    replace_blender_file_commands()
    token_migration()


def add_repository_settings_table():
    repository.create_settings_table()
    repository.create_settings_row(autouser=0)


def add_work_version_extension_to_work_envs():
    project_name = environment.get_project_name()
    if not project_name:
        return
    columns_rows = db_utils.get_table_description('project', 'work_envs')
    if columns_rows:
        columns_names = [row['column_name'] for row in columns_rows]
        if 'work_version_extension' not in columns_names:
            sql_cmd = "ALTER TABLE work_envs ADD COLUMN IF NOT EXISTS work_version_extension text;"
            if db_utils.execute_sql(sql_cmd, 'project', 0, None, 0):
                logger.info(
                    "work_version_extension column added to work_envs table")

    project.create_work_versions_extensions_table(project_name)
    softwares_names = project.get_softwares_names_list()
    if not softwares_names:
        return
    for software_name in softwares_names:
        if software_name not in assets_vars._work_versions_extensions_dic_.keys():
            continue
        software_id = project.get_software_data_by_name(software_name, 'id')
        if not software_id:
            continue
        if not project.get_default_work_version_extension_row(software_id, ignore_warning=True):
            default_ext = assets_vars._work_versions_extensions_dic_[
                software_name][0]
            project.create_work_version_extension_row(software_id, default_ext)


def replace_blender_file_commands():
    blender_id = project.get_software_data_by_name('blender', 'id')
    project.set_software_file_command(
        blender_id, softwares_vars._file_command_['blender'])
    project.set_software_batch_file_command(
        blender_id, softwares_vars._batch_file_command_['blender'])

def token_migration():
    """
    This function is responsible for creating the 'session_tokens' table in the database.
    It checks if the table already exists, and if not, it creates it with the specified schema.
    The table includes columns for id, token, user_id, and project_id, with appropriate constraints.
    """
    repository.create_session_token_table()