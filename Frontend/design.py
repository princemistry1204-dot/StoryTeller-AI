# design.py
# This file contains the visual design system for the Fable AI Storyteller.
# Purely CSS and HTML structural references, no JS logic.

MODERN_CSS = """
<!doctype html>
<html lang="en">
<head>
<style>
:root {
    /* Modern Digital Library Theme */
    --bg: #0f0e0d;
    --paper: #1a1816;
    --panel: #24211e;
    --panel2: #2d2a27;
    --ink: #f5eee4;
    --muted: #a69c94;
    --line: #3d3833;
    --accent: #d4af37; /* Soft Gold */
    --accent2: #c5a059;
    --moral: #1e231a;
    --moral-line: #4a543c;
    --bubble-user: #d4af37;
    --bubble-ai: #2d2a27;
    --shadow: 0 12px 40px rgba(0,0,0,0.5);
    --story-size: 19px;
    --story-font: 'Merriweather', Georgia, 'Times New Roman', serif;
    --ui-font: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
}

@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;700&family=Merriweather:wght@400;700&display=swap');

* { box-sizing: border-box; }
body {
    margin: 0;
    background: var(--bg);
    color: var(--ink);
    font: 15px/1.6 var(--ui-font);
    transition: background .3s, color .3s;
}

/* --- Animations --- */
@keyframes fadeIn {
    from { opacity: 0; transform: translateY(10px); }
    to { opacity: 1; transform: translateY(0); }
}

@keyframes shimmer {
    0% { background-position: -200% 0; }
    100% { background-position: 200% 0; }
}

.animate-fade {
    animation: fadeIn 0.4s ease-out forwards;
}

.shimmer {
    background: linear-gradient(90deg, var(--panel) 25%, var(--panel2) 50%, var(--panel) 75%);
    background-size: 200% 100%;
    animation: shimmer 2s infinite linear;
    color: transparent !important;
}

/* --- Brand & Typography --- */
.brand {
    display: flex;
    align-items: center;
    gap: 11px;
    font-family: var(--story-font);
    font-size: 24px;
    font-weight: 700;
    color: var(--accent);
}

/* --- Auth & Cards --- */
.auth-container {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    width: 100%;
    margin: 0 auto;
}

.auth-card {
    width: min(480px, 90%);
    background: var(--paper);
    border: 1px solid var(--line);
    border-radius: 24px;
    padding: clamp(32px, 5vw, 48px);
    box-shadow: var(--shadow);
    margin: 0 auto;
}

/* --- Layout Elements --- */
.sidebar-content {
    background: var(--panel);
    border-right: 1px solid var(--line);
}

.section-label {
    font-size: 11px;
    text-transform: uppercase;
    letter-spacing: .1em;
    color: var(--muted);
    font-weight: 700;
    margin: 24px 0 12px;
}

/* --- Story Reading View --- */
.reading-container {
    max-width: 800px;
    margin: 0 auto;
    animation: fadeIn 0.6s ease-out;
}

.story-title {
    font: 700 48px/1.1 var(--story-font);
    text-align: center;
    color: var(--accent);
    margin-bottom: 32px;
}

.story-card {
    background: var(--paper);
    border: 1px solid var(--line);
    border-radius: 24px;
    padding: clamp(32px, 6vw, 64px);
    box-shadow: var(--shadow);
    position: relative;
    line-height: 1.8;
}

.story-text {
    font: var(--story-size)/1.8 var(--story-font);
    color: var(--ink);
}

.story-image {
    width: 100%;
    border-radius: 16px;
    border: 1px solid var(--line);
    margin: 24px 0;
    display: block;
    animation: fadeIn 0.8s ease-out;
}

/* --- Info Boxes (Summary & Key Points) --- */
.info-box {
    background: var(--panel);
    border: 1px solid var(--line);
    border-radius: 16px;
    padding: 24px;
    margin-top: 24px;
    animation: fadeIn 0.8s ease-out;
}

.info-box h3 {
    margin: 0 0 10px;
    font: 700 18px var(--story-font);
    color: var(--accent);
}

.info-box p, .info-box li {
    color: var(--muted);
    font-size: 15px;
    line-height: 1.7;
}

.info-box ul {
    margin: 0;
    padding-left: 22px;
}

.info-box li {
    margin-bottom: 6px;
}

/* --- Moral Box --- */
.moral-box {
    display: grid;
    grid-template-columns: 48px 1fr;
    gap: 16px;
    background: var(--moral);
    border: 1px solid var(--moral-line);
    border-radius: 16px;
    padding: 24px;
    margin-top: 32px;
    animation: fadeIn 0.8s ease-out;
}

.moral-icon {
    width: 48px;
    height: 48px;
    border-radius: 12px;
    display: grid;
    place-items: center;
    background: var(--panel);
    color: var(--accent);
    font: 24px var(--story-font);
}

.moral h3 {
    margin: 0 0 6px;
    font: 700 20px var(--story-font);
    color: var(--accent);
}

.moral p {
    margin: 0;
    color: var(--muted);
    font-size: 16px;
}

/* --- Chat Interface --- */
.bubble {
    max-width: 85%;
    padding: 16px 20px;
    border-radius: 20px;
    margin-bottom: 16px;
    font-size: 15px;
    line-height: 1.5;
    box-shadow: 0 4px 12px rgba(0,0,0,0.1);
    animation: fadeIn 0.3s ease-out;
}

.bubble.user {
    margin-left: auto;
    background: var(--bubble-user);
    color: #000;
    font-weight: 500;
    border-bottom-right-radius: 4px;
}

.bubble.ai {
    background: var(--bubble-ai);
    border: 1px solid var(--line);
    color: var(--ink);
    border-bottom-left-radius: 4px;
}

/* --- Prompt Chips --- */
.prompt-chip {
    display: inline-block;
    padding: 8px 16px;
    border: 1px solid var(--line);
    border-radius: 100px;
    background: var(--panel);
    color: var(--muted);
    cursor: pointer;
    font-size: 13px;
    transition: all 0.2s;
    margin: 4px;
}

.prompt-chip:hover {
    border-color: var(--accent);
    color: var(--accent);
    background: var(--panel2);
}

/* --- Utility --- */
.eyebrow {
    text-transform: uppercase;
    letter-spacing: .2em;
    font-size: 12px;
    font-weight: 700;
    opacity: .7;
    color: var(--accent);
    text-align: center;
}
</style>
</head>
</html>
"""

def render_connection_status(status_text, is_connected):
    status_color = "#4caf50" if is_connected else "#f44336"
    return f"""
    <div style="display: flex; align-items: center; gap: 8px; font-size: 13px; color: var(--muted); padding: 8px; border-radius: 8px; background: var(--panel);">
        <span style="color: {status_color};">●</span>
        <span style="font-weight: 500;">{status_text}</span>
    </div>
    """

def render_hero(title, subtitle):
    return f"""
    <div class="hero" style="text-align: center; margin-bottom: 48px; animation: fadeIn 0.8s ease-out;">
        <div class="eyebrow">Welcome to Fable</div>
        <h1 style="font: clamp(40px, 6vw, 72px)/1.1 var(--story-font); letter-spacing:-2px; margin: 24px 0; color: var(--accent);">{title}</h1>
        <p style="font: 18px/1.6 var(--story-font); max-width:650px; margin: 0 auto; color: var(--muted); opacity: .9;">{subtitle}</p>
    </div>
    """

def render_chat_message(role, content):
    message_class = "user" if role == "user" else "ai"
    return f"""
    <div class="bubble {message_class}">
        {content}
    </div>
    """

def render_story_container(title, story, moral, summary="", key_points=None, images=None):
    summary_html = ""
    if summary:
        summary_html = f"""
        <div class="info-box">
            <h3>📋 Summary</h3>
            <p>{summary}</p>
        </div>"""

    key_points_html = ""
    if key_points:
        items = "".join(f"<li>{kp}</li>" for kp in key_points)
        key_points_html = f"""
        <div class="info-box">
            <h3>🗝️ Key Points to Remember</h3>
            <ul>{items}</ul>
        </div>"""

    images_html = ""
    if images:
        imgs = "".join(f'<img class="story-image" src="{img}" alt="Story illustration" loading="lazy">' for img in images)
        images_html = f'<div class="story-gallery" style="margin-top: 32px;">{imgs}</div>'

    return f"""
    <div class="reading-container">
        <h1 class="story-title">{title}</h1>
        <div class="story-card">
            <div class="story-text">
                {story}
            </div>
        </div>
        {images_html}
        {summary_html}
        {key_points_html}
        <div class="moral-box">
            <div class="moral-icon">🌟</div>
            <div class="moral">
                <h3>Moral of the Story</h3>
                <p>{moral}</p>
            </div>
        </div>
    </div>
    """
