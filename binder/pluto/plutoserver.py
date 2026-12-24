def setup_plutoserver():
    return {
        "command": ["sh", "/opt/pluto/start_server.sh"],
        "environment": {
            "JSP_PORT": "{port}",
        },
        "timeout": 60,
        "launcher_entry": {
            "title": "Pluto.jl",
        },
    }
