# Always On Top - Anki Add-on
# Keeps the Anki main window above all other windows.
# Toggle via View menu or keyboard shortcut (Ctrl+Shift+T / ⌃⇧T).
#
# Compatible with Anki 2.1.50+ (Qt5 and Qt6).
#
# License: MIT

from aqt import mw, gui_hooks
from aqt.qt import Qt, QAction, QKeySequence
from aqt.utils import tooltip

# ---------------------------------------------------------------------------
# Core logic
# ---------------------------------------------------------------------------

_is_on_top = False


def set_always_on_top(enabled: bool) -> None:
    """
    Toggle the WindowStaysOnTopHint flag on the main window.

    setWindowFlags() is a Qt call that internally hides and re-parents the
    window, so we must call show() afterwards. We also save and restore the
    window geometry so it doesn't jump around.
    """
    global _is_on_top
    _is_on_top = enabled

    geom = mw.geometry()
    was_maximized = mw.isMaximized()

    flags = mw.windowFlags()
    if enabled:
        flags |= Qt.WindowType.WindowStaysOnTopHint
    else:
        flags &= ~Qt.WindowType.WindowStaysOnTopHint

    mw.setWindowFlags(flags)

    if was_maximized:
        mw.showMaximized()
    else:
        mw.setGeometry(geom)
        mw.show()

    mw.activateWindow()
    mw.raise_()


# ---------------------------------------------------------------------------
# Menu setup
# ---------------------------------------------------------------------------

def _on_toggle() -> None:
    action = getattr(mw, "_always_on_top_action", None)
    if action is None:
        return
    enabled = action.isChecked()
    set_always_on_top(enabled)
    state = "ON" if enabled else "OFF"
    tooltip(f"Always on top: {state}")


def _setup_menu() -> None:
    action = QAction("Always on Top", mw)
    action.setCheckable(True)
    action.setChecked(False)
    action.setShortcut(QKeySequence("Ctrl+Shift+T"))
    action.triggered.connect(_on_toggle)

    menu = getattr(mw.form, "menuView", None)
    if menu is None:
        menu = mw.form.menuTools
    menu.addSeparator()
    menu.addAction(action)

    mw._always_on_top_action = action


gui_hooks.main_window_did_init.append(_setup_menu)
