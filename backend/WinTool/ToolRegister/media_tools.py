from WinTool.Tools.media import (
    play, pause, play_pause, next_track, previous_track,
    stop, volume_up, volume_down, mute, open_file, open_spotify,
)

TOOL_REGISTRY = {
    "media_play":           lambda args: play(),
    "media_pause":          lambda args: pause(),
    "media_play_pause":     lambda args: play_pause(),
    "media_next_track":     lambda args: next_track(),
    "media_previous_track": lambda args: previous_track(),
    "media_stop":           lambda args: stop(),
    "media_volume_up":      lambda args: volume_up(),
    "media_volume_down":    lambda args: volume_down(),
    "media_mute":           lambda args: mute(),
    "media_open_file":      lambda args: open_file(args["file_path"]),
    "media_open_spotify":   lambda args: open_spotify(),
}
