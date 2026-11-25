#!/usr/bin/python3
"""
Description: setup up the A-ops utils module.
"""
import os
import sysconfig

from setuptools import find_packages, setup

MAP_XML = os.path.join(sysconfig.get_paths()["purelib"], "vulcanus", "restful", "resp")
setup(
    name="aops-vulcanus",
    version="2.1.0",
    packages=find_packages(),
    install_requires=[
        "concurrent-log-handler",
        "xmltodict",
        "PyYAML",
        "marshmallow>=3.13.0",
        "xlrd",
        "requests",
        "SQLAlchemy",
        "elasticsearch>=7,<8",
        "Flask_RESTful",
        "Flask",
        "Flask-APScheduler",
        "apscheduler",
        "retrying",
        "kazoo",
        "PyJWT",
        "redis",
        "cryptography",
        "kafka-python",
    ],
    extras_require={
        "prometheus": ["prometheus-api-client"],
    },
    data_files=[
        ("/etc/aops", ["conf/aops-config.yml"]),
        (MAP_XML, ["vulcanus/restful/resp/map.xml"]),
    ],
    zip_safe=False,
)
