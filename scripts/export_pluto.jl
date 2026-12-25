using Pkg

Pkg.activate(; temp=true)
Pkg.add(PackageSpec(name="PlutoSliderServer", version="1"))

import PlutoSliderServer

output_dir = length(ARGS) >= 1 ? ARGS[1] : joinpath("_book", "pluto")
cache_dir = length(ARGS) >= 2 ? ARGS[2] : joinpath(".pluto_cache")
notebook_dir = joinpath("examples", "julia", "notebooks")

PlutoSliderServer.export_directory(
    notebook_dir;
    Export_output_dir=output_dir,
    Export_cache_dir=cache_dir,
    Export_baked_notebookfile=false,
    Export_baked_state=false,
    Export_offer_binder=true,
    Export_binder_url="https://mybinder.org/v2/gh/IraitzM/optimization-manual/main",
    Export_number_of_parallel_tasks=1,
)

for notebook in sort(readdir(notebook_dir; join=true))
    endswith(notebook, ".jl") || continue
    name = basename(notebook)
    html_path = joinpath(output_dir, splitext(name)[1] * ".html")
    isfile(html_path) || continue
    html = read(html_path, String)
    write(
        html_path,
        replace(
            html,
            "window.pluto_notebookfile = \"$(name)\"" =>
                "window.pluto_notebookfile = \"examples/julia/notebooks/$(name)\"",
        ),
    )
end
