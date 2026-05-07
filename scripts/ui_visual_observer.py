"""Workbench UI visual observer for TASK-DVR-004.

Opens the Workbench URL, logs in as the driver demo user, captures a screenshot,
and writes a visual review placeholder. This script intentionally does not import
or modify DaDa project code.
"""
from __future__ import annotations

import argparse
from pathlib import Path
from typing import Iterable

DEFAULT_URL = "http://192.168.31.240:8503/"
DEFAULT_USERNAME = "driver_demo"
DEFAULT_PASSWORD = "driver123"
DEFAULT_SCREENSHOT = Path("runtime/screenshots/TASK-DVR-004/driver_page.png")
DEFAULT_REVIEW = Path("runtime/visual_review/TASK-DVR-004/VISUAL_REVIEW.md")


def first_visible(page, selectors: Iterable[str], timeout: int = 1500):
    """Return the first visible locator matching any selector."""
    for selector in selectors:
        locator = page.locator(selector).first
        try:
            locator.wait_for(state="visible", timeout=timeout)
            return locator
        except Exception:
            continue
    return None


def fill_first(page, selectors: Iterable[str], value: str, label: str) -> None:
    locator = first_visible(page, selectors)
    if locator is None:
        raise RuntimeError(f"Could not find visible {label} input")
    locator.fill(value)


def click_first(page, selectors: Iterable[str], label: str) -> None:
    locator = first_visible(page, selectors)
    if locator is None:
        raise RuntimeError(f"Could not find visible {label} control")
    locator.click()


def write_review(path: Path, target_url: str, screenshot_path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        "# Visual Review Placeholder\n\n"
        f"- Task: TASK-DVR-004\n"
        f"- Target URL: {target_url}\n"
        f"- Screenshot: {screenshot_path.as_posix()}\n"
        "- Reviewer notes: Pending manual review.\n\n"
        "## Checklist\n\n"
        "- [ ] Login page rendered correctly\n"
        "- [ ] Driver page loaded after authentication\n"
        "- [ ] Header, shell, cards, and navigation are visually inspectable\n"
        "- [ ] No obvious layout clipping in captured viewport\n",
        encoding="utf-8",
    )


def run_observer(args):
    from pathlib import Path
    from playwright.sync_api import sync_playwright

    screenshot_path = Path(args.screenshot)
    review_path = Path(args.review)

    screenshot_path.parent.mkdir(parents=True, exist_ok=True)
    review_path.parent.mkdir(parents=True, exist_ok=True)

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=not args.headed)

        # 关键：新建干净 context，避免继承你手动登录过的车公司端 session
        context = browser.new_context(
            viewport={"width": args.width, "height": args.height},
            device_scale_factor=1,
            is_mobile=args.width <= 500,
            has_touch=args.width <= 500,
        )

        page = context.new_page()
        page.goto(args.url, wait_until="networkidle", timeout=args.timeout)

        # 尝试清理 local/session storage，避免 Streamlit 残留状态
        try:
            page.evaluate("window.localStorage.clear(); window.sessionStorage.clear();")
            page.reload(wait_until="networkidle", timeout=args.timeout)
        except Exception:
            pass

        page.wait_for_timeout(1000)

        # 尝试登录：如果找不到输入框，认为已经进入页面
        inputs = page.locator("input").all()
        visible_inputs = []

        for item in inputs:
            try:
                if item.is_visible():
                    visible_inputs.append(item)
            except Exception:
                pass

        if len(visible_inputs) >= 2:
            visible_inputs[0].fill(args.username)
            visible_inputs[1].fill(args.password)

            clicked = False
            for text in ["登录", "Login", "Sign in", "登入"]:
                try:
                    btn = page.get_by_role("button", name=text)
                    if btn.count() > 0:
                        btn.first.click()
                        clicked = True
                        break
                except Exception:
                    pass

            if not clicked:
                visible_buttons = []
                buttons = page.locator("button").all()

                for b in buttons:
                    try:
                        txt = (b.inner_text() or "").strip()
                        if b.is_visible() and txt:
                            visible_buttons.append((txt, b))
                    except Exception:
                        pass

                login_keywords = ["登录", "Login", "Sign in", "登入"]

                for txt, b in visible_buttons:
                    if any(k.lower() in txt.lower() for k in login_keywords):
                        b.click()
                        clicked = True
                        break

                if not clicked:
                    raise RuntimeError(
                        "Could not find visible login button. "
                        f"Visible buttons: {[x[0] for x in visible_buttons]}"
                    )

            page.wait_for_timeout(2000)
        else:
            print("[INFO] login inputs not found; assuming already logged in or no login page")

        # 等页面稳定
        page.wait_for_timeout(args.settle_ms)

        # 截图
        page.screenshot(path=str(screenshot_path), full_page=True)

        # 写 review 占位报告
        review_text = f"""# Visual Review

## URL

{args.url}

## Screenshot

{screenshot_path}

## Viewport

{args.width} x {args.height}

## Status

screenshot_captured

## Notes

This is an automated visual observer screenshot.
Please review whether the current page is the expected Driver side page.
"""

        review_path.write_text(review_text, encoding="utf-8")

        browser.close()

        print("========== UI VISUAL OBSERVER COMPLETE ==========")
        print(f"[URL] {args.url}")
        print(f"[SCREENSHOT] {screenshot_path}")
        print(f"[REVIEW] {review_path}")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Capture Workbench driver UI screenshot for visual review.")
    parser.add_argument("--url", default=DEFAULT_URL)
    parser.add_argument("--username", default=DEFAULT_USERNAME)
    parser.add_argument("--password", default=DEFAULT_PASSWORD)
    parser.add_argument("--screenshot", default=str(DEFAULT_SCREENSHOT))
    parser.add_argument("--review", default=str(DEFAULT_REVIEW))
    parser.add_argument("--width", type=int, default=390)
    parser.add_argument("--height", type=int, default=844)
    parser.add_argument("--timeout", type=int, default=30000)
    parser.add_argument("--settle-ms", type=int, default=1500)
    parser.add_argument("--headed", action="store_true")
    return parser.parse_args()


if __name__ == "__main__":
    run_observer(parse_args())
