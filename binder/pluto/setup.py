from setuptools import setup

setup(
    name="jupyter-pluto-proxy",
    version="0.1.0",
    py_modules=["plutoserver"],
    entry_points={
        "jupyter_serverproxy_servers": [
            "pluto = plutoserver:setup_plutoserver",
        ]
    },
    install_requires=["jupyter-server-proxy"],
)
