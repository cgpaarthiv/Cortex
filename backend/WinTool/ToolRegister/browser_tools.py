from WinTool.Tools.browser import (
    open_url, search_web, google_search, new_tab,
    reload, go_back, go_forward, close_tab, new_window, find_on_page,
    youtube_play,
)

TOOL_REGISTRY = {
    "browser_open_url":      lambda args: open_url(args["url"]),
    "browser_search":        lambda args: search_web(args["query"]),
    "browser_google_search": lambda args: google_search(args["query"]),
    "browser_new_tab":       lambda args: new_tab(args.get("url", "")),
    "browser_reload":        lambda args: reload(),
    "browser_back":          lambda args: go_back(),
    "browser_forward":       lambda args: go_forward(),
    "browser_close_tab":     lambda args: close_tab(),
    "browser_new_window":    lambda args: new_window(),
    "browser_find_on_page":  lambda args: find_on_page(args["text"]),
    "browser_youtube_play":  lambda args: youtube_play(args["query"]),
    "media_youtube_play":    lambda args: youtube_play(args["query"]),  # alias
}
