import subprocess
from dataclasses import dataclass
from enum import Enum


class AppCategory(Enum):
    CODE_EDITOR = "code_editor"
    AI_TOOL = "ai_tool"
    EMAIL = "email"
    CHAT = "chat"
    TERMINAL = "terminal"
    DEFAULT = "default"


# Bundle ID prefixes / app names → category
_BUNDLE_MAP: dict[str, AppCategory] = {
    # Code editors
    "com.microsoft.VSCode": AppCategory.CODE_EDITOR,
    "com.todesktop.230313mzl4w4u92": AppCategory.CODE_EDITOR,  # Cursor
    "com.exafunction.windsurf": AppCategory.CODE_EDITOR,
    "dev.zed.Zed": AppCategory.CODE_EDITOR,
    "com.apple.dt.Xcode": AppCategory.CODE_EDITOR,
    "com.sublimetext": AppCategory.CODE_EDITOR,
    "com.jetbrains": AppCategory.CODE_EDITOR,
    "com.googlecode.iterm2": AppCategory.TERMINAL,
    "com.apple.Terminal": AppCategory.TERMINAL,
    "dev.warp.Warp": AppCategory.TERMINAL,
    "net.kovidgoyal.kitty": AppCategory.TERMINAL,
    "com.github.wez.wezterm": AppCategory.TERMINAL,
    # Email
    "com.apple.mail": AppCategory.EMAIL,
    "com.microsoft.Outlook": AppCategory.EMAIL,
    "com.readdle.smartemail": AppCategory.EMAIL,
    # Chat / messaging
    "com.tinyspeck.slackmacgap": AppCategory.CHAT,
    "com.apple.MobileSMS": AppCategory.CHAT,
    "net.whatsapp.WhatsApp": AppCategory.CHAT,
    "com.hnc.Discord": AppCategory.CHAT,
    "ru.keepcoder.Telegram": AppCategory.CHAT,
    "com.microsoft.teams2": AppCategory.CHAT,
}

# Browser tab titles that hint at specific categories
_BROWSER_TITLE_HINTS: dict[str, AppCategory] = {
    "ChatGPT": AppCategory.AI_TOOL,
    "Claude": AppCategory.AI_TOOL,
    "Gemini": AppCategory.AI_TOOL,
    "Perplexity": AppCategory.AI_TOOL,
    "Gmail": AppCategory.EMAIL,
    "Outlook": AppCategory.EMAIL,
    "Slack": AppCategory.CHAT,
    "Discord": AppCategory.CHAT,
    "Messages": AppCategory.CHAT,
}

_BROWSER_BUNDLES = {
    "com.apple.Safari",
    "com.google.Chrome",
    "org.mozilla.firefox",
    "com.brave.Browser",
    "com.microsoft.edgemac",
    "company.thebrowser.Browser",  # Arc
    "com.vivaldi.Vivaldi",
}


# Formatting guidance per category
CATEGORY_PROMPTS: dict[AppCategory, str] = {
    AppCategory.CODE_EDITOR: (
        "The user is dictating into a CODE EDITOR. Format the text as a clear, "
        "well-structured instruction or code comment. Preserve all technical terms, "
        "variable names, function names, and programming jargon exactly. "
        "Use precise developer language."
    ),
    AppCategory.AI_TOOL: (
        "The user is dictating a PROMPT for an AI assistant. Format the text as a "
        "clear, well-structured prompt or instruction. Organize the request logically. "
        "Preserve all specific requirements and technical details."
    ),
    AppCategory.EMAIL: (
        "The user is dictating an EMAIL. Format with proper sentence structure and "
        "paragraph breaks. Use a professional but natural tone. Keep the formatting "
        "clean and readable."
    ),
    AppCategory.CHAT: (
        "The user is dictating a CHAT MESSAGE. Keep the tone conversational and concise. "
        "Don't over-formalize — this should read like a natural message, not an essay."
    ),
    AppCategory.TERMINAL: (
        "The user is dictating into a TERMINAL. They may be dictating a command or "
        "a message. Preserve any technical terms and command-like phrasing exactly."
    ),
    AppCategory.DEFAULT: (
        "Format the text in a clean, general-purpose style with proper punctuation "
        "and grammar."
    ),
}


@dataclass(frozen=True)
class AppContext:
    app_name: str
    bundle_id: str
    window_title: str
    category: AppCategory

    @property
    def category_prompt(self) -> str:
        return CATEGORY_PROMPTS[self.category]


def _run_osascript(script: str) -> str:
    try:
        result = subprocess.run(
            ["osascript", "-e", script],
            capture_output=True, text=True, timeout=2,
        )
        return result.stdout.strip() if result.returncode == 0 else ""
    except (subprocess.TimeoutExpired, Exception):
        return ""


def _classify_bundle(bundle_id: str) -> AppCategory | None:
    """Match bundle ID against known apps. Supports prefix matching for JetBrains etc."""
    if bundle_id in _BUNDLE_MAP:
        return _BUNDLE_MAP[bundle_id]
    for prefix, category in _BUNDLE_MAP.items():
        if bundle_id.startswith(prefix):
            return category
    return None


def _classify_browser_title(title: str) -> AppCategory | None:
    """Check browser window title for hints about the active web app."""
    for hint, category in _BROWSER_TITLE_HINTS.items():
        if hint.lower() in title.lower():
            return category
    return None


def detect_context() -> AppContext:
    """Detect the frontmost application and return context for the refiner."""
    bundle_id = _run_osascript(
        'tell application "System Events" to get bundle identifier '
        'of first application process whose frontmost is true'
    )
    app_name = _run_osascript(
        'tell application "System Events" to get name '
        'of first application process whose frontmost is true'
    )
    window_title = _run_osascript(
        'tell application "System Events" to get name of front window '
        'of first application process whose frontmost is true'
    )

    # Determine category
    category = _classify_bundle(bundle_id)

    # For browsers, check the window title for web app hints
    if category is None and bundle_id in _BROWSER_BUNDLES:
        category = _classify_browser_title(window_title) or AppCategory.DEFAULT

    if category is None:
        category = AppCategory.DEFAULT

    return AppContext(
        app_name=app_name,
        bundle_id=bundle_id,
        window_title=window_title,
        category=category,
    )
