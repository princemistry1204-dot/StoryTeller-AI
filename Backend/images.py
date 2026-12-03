import urllib.parse

# Pollinations.ai - free image generation (Flux model), no API key required.
# Images are generated on-demand when the URL is loaded by the client.
IMAGE_BASE_URL = "https://image.pollinations.ai/prompt"


def build_image_url(prompt, seed=0, width=1024, height=576):
    encoded_prompt = urllib.parse.quote(str(prompt)[:500])
    params = urllib.parse.urlencode({
        "width": width,
        "height": height,
        "seed": seed,
        "model": "flux",
        "nologo": "true",
    })
    return f"{IMAGE_BASE_URL}/{encoded_prompt}?{params}"


def get_story_image_urls(prompts):
    return [build_image_url(p, seed=1000 + i) for i, p in enumerate(prompts)]
