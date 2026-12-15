Bambu Lab printer/process/filament profiles used to build the project
settings in the .3mf files, copied from the Bambu Studio source at release
tag v02.09.02.65 (only the files the A1 + PLA/TPU/PETG presets inherit from).

They are pinned to that release on purpose: profiles from a newer Bambu
Studio contain settings an older Bambu Studio doesn't know. When it meets
one it stops reading the settings, says "The 3mf file has invalid config,
load geometry data only", and drops the plates and colours.
