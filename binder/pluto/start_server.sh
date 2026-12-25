#!/bin/sh
cd "${HOME}"
exec julia --project="${HOME}/.pluto-env" --optimize=0 /opt/pluto/start_server.jl
