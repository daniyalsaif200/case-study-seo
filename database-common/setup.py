from setuptools import find_packages, setup

requirements = [
    "sqlalchemy==2.0.44",
    "pymysql==1.1.2",
    "beanie==2.0.0",
    "motor==3.7.1",
    "databases[postgresql]==0.9.0",
    "psycopg2-binary==2.9.11",
    "sqlmodel==0.0.27",
]

setup(
    name="database-common",
    packages=find_packages(include=["database_common", "database_common.*"]),
    install_requires=requirements,
)
