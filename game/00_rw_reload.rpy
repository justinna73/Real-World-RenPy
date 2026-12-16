# A script reload can resume a save in the middle of a school day. Refresh
# its Python dependencies before world.rpy binds them, including the first
# reload from builds that did not register config.reload_modules yet.
init -900 python hide:
    import importlib
    import sys

    for name in ("rw_locale", "rw_en_display", "rw_en_catalog", "rw_en_chat", "rw_en_ui", "rw_en_ai", "rw_en_story", "rw_en_tension", "rw_extra", "rw_school_names", "rw_acting", "rw_visit", "rw_storybook", "rw_tension", "rw_school_meet", "rw_school_beats", "rw_agents", "rw_presence", "rw_scenery", "rw_date_intent", "rw_plans", "rw_first_encounter", "rw_choices", "rw_clock", "rw_club_scene", "rw_arrival", "rw_ox", "rw_life", "rw_progress", "rw_school_text", "rw_days", "rw_classroom", "rw_forks", "rw_forks_local"):
        if name not in config.reload_modules:
            config.reload_modules.append(name)
        sys.modules.pop(name, None)

    # Existing game modules share this client object. Keep its identity and
    # session, so reloading scripts does not detach an in-flight response.
    if "rw" in sys.modules:
        importlib.reload(sys.modules["rw"])
