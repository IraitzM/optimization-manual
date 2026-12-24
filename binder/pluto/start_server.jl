import Pluto

@assert haskey(ENV, "JSP_PORT")

Pluto.run(;
    host="0.0.0.0",
    port=parse(Int64, ENV["JSP_PORT"]),
    include(joinpath(@__DIR__, "pluto_server_config.jl"))...,
)
