from django.template.loader import render_to_string
from playwright.sync_api import sync_playwright


def card_png(template_name, context=None):

    html = render_to_string(
        template_name,
        context or {}
    )

    with sync_playwright() as p:

        browser = p.chromium.launch()

        page = browser.new_page(
            viewport={
                "width": 638,
                "height": 1013
            },
            device_scale_factor=2
        )

        page.set_content(
            html,
            wait_until="networkidle"
        )

        image = page.screenshot(
            type="png",
            full_page=True
        )

        browser.close()

    return image