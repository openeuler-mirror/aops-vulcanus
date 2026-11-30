#!/usr/bin/python3
# ******************************************************************************
# Copyright (c) Huawei Technologies Co., Ltd. 2021-2023. All rights reserved.
# licensed under the Mulan PSL v2.
# You can use this software according to the terms and conditions of the Mulan PSL v2.
# You may obtain a copy of Mulan PSL v2 at:
#     http://license.coscl.org.cn/MulanPSL2
# THIS SOFTWARE IS PROVIDED ON AN "AS IS" BASIS, WITHOUT WARRANTIES OF ANY KIND, EITHER EXPRESS OR
# IMPLIED, INCLUDING BUT NOT LIMITED TO NON-INFRINGEMENT, MERCHANTABILITY OR FIT FOR A PARTICULAR
# PURPOSE.
# See the Mulan PSL v2 for more details.
# ******************************************************************************/
"""
Time:
Author:
Description: log module.
"""
import os
import stat
import logging
from concurrent_log_handler import ConcurrentRotatingFileHandler

from vulcanus.conf import configuration


LOG_DIR_MODE = 0o750
PRESERVED_DIR_MODE_BITS = stat.S_ISUID | stat.S_ISGID | stat.S_ISVTX


def _prepare_log_dir(log_dir):
    """
    Create the log directory or normalize its permissions.

    Args:
        log_dir (str): log directory path
    """
    os.makedirs(log_dir, mode=LOG_DIR_MODE, exist_ok=True)
    try:
        current_mode = stat.S_IMODE(os.stat(log_dir).st_mode)
        desired_mode = LOG_DIR_MODE | (current_mode & PRESERVED_DIR_MODE_BITS)
        if current_mode != desired_mode:
            os.chmod(log_dir, desired_mode)
    except OSError as error:
        logging.getLogger(__name__).warning(
            "Failed to set permissions on log directory %s: %s",
            log_dir,
            error
        )


class Logger:
    """
    Logger class.
    """

    def __init__(self):
        """
        Class instance initialization.
        """
        log_dir = configuration.log.log_dir
        _prepare_log_dir(log_dir)

        self.__log_name = os.path.join(log_dir, "aops.log")
        self.__log_level = configuration.log.log_level
        self.__max_bytes = configuration.log.max_bytes
        self.__backup_count = configuration.log.backup_count
        self.__log_format = logging.Formatter(
            "%(asctime)s %(levelname)s %(module)s/%(funcName)s/%(lineno)s: %(message)s"
        )

        self.check()

    def check(self):
        """
        check whether parameter is valid.
        """
        self.__check_integer(self.__max_bytes, "max bytes")
        self.__check_integer(self.__backup_count, "backup count")

    @staticmethod
    def __check_integer(arg, comment):
        """
        check parameter of which type is int.

        Args:
            arg(int): parameter need to be checked.
            comment(str): decription.

        Raises:
            ValueError
        """
        if not isinstance(arg, int) or arg <= 0:
            raise ValueError("Invalid arg: %s: %r" % (comment, arg))

    def __create_logger(self):
        """
        create logger and set log level.

        Returns:
            logger
        """
        logger = logging.getLogger(__name__)
        logger.setLevel(self.__log_level)
        return logger

    def __console_logger(self):
        """
        create stream handler for logging to console.

        Returns:
            StreamHandler
        """
        # output log to the console
        console_handler = logging.StreamHandler()
        console_handler.setFormatter(self.__log_format)
        # console_handler.setLevel(level='DEBUG')

        return console_handler

    def __file_rotate_logger(self):
        """
        create rotated file handler for logging to file using size rotating.

        Returns:
            ConcurrentRotatingFileHandler
        """
        # log logrotate
        rotate_handler = ConcurrentRotatingFileHandler(
            filename=self.__log_name,
            mode="a",
            maxBytes=self.__max_bytes,
            backupCount=self.__backup_count,
            encoding="utf-8",
            chmod=(stat.S_IRUSR | stat.S_IWUSR | stat.S_IRGRP),
        )
        rotate_handler.setFormatter(self.__log_format)

        return rotate_handler

    def get_logger(self):
        """
        get logger with handler.

        Returns:
            logger object
        """
        logger = self.__create_logger()

        logger.addHandler(self.__console_logger())
        logger.addHandler(self.__file_rotate_logger())

        return logger


LOGGER = Logger().get_logger()
