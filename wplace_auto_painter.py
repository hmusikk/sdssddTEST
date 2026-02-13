#!/usr/bin/env python3
"""Automate WPLACE painting using on-screen color sampling.

Requires:
- pyautogui (for screen + clicks)
- keyboard (for hotkey)
"""
from __future__ import annotations

import argparse
import json
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Tuple

import keyboard
import pyautogui


def hex_from_rgb(rgb: Tuple[int, int, int]) -> str:
    return "#{:02X}{:02X}{:02X}".format(*rgb)


def closest_color(target: str, palette: Dict[str, Tuple[int, int]]) -> str:
    def to_rgb(h: str) -> Tuple[int, int, int]:
        h = h.lstrip("#")
        return tuple(int(h[i : i + 2], 16) for i in (0, 2, 4))

    tr, tg, tb = to_rgb(target)
    best = None
    best_dist = float("inf")
    for hex_color in palette:
        r, g, b = to_rgb(hex_color)
        dist = (tr - r) ** 2 + (tg - g) ** 2 + (tb - b) ** 2
        if dist < best_dist:
            best_dist = dist
            best = hex_color
    if best is None:
        raise ValueError("Palette is empty")
    return best


@dataclass
class Config:
    palette: Dict[str, Tuple[int, int]]
    default_click_delay_s: float
    picker_key: str
    paint_key: str

    @staticmethod
    def load(path: Path) -> "Config":
        data = json.loads(path.read_text())
        palette = {
            k: (v["x"], v["y"]) for k, v in data.get("palette", {}).items()
        }
        return Config(
            palette=palette,
            default_click_delay_s=float(data.get("default_click_delay_s", 0.05)),
            picker_key=str(data.get("picker_key", "i")),
            paint_key=str(data.get("paint_key", "space")),
        )


def paint_once(cfg: Config) -> None:
    x, y = pyautogui.position()
    rgb = pyautogui.screenshot().getpixel((x, y))
    target_hex = hex_from_rgb(rgb)
    chosen_hex = (
        target_hex if target_hex in cfg.palette else closest_color(target_hex, cfg.palette)
    )
    swatch_x, swatch_y = cfg.palette[chosen_hex]

    keyboard.press_and_release(cfg.picker_key)
    time.sleep(cfg.default_click_delay_s)
    pyautogui.click(swatch_x, swatch_y)
    time.sleep(cfg.default_click_delay_s)
    keyboard.press_and_release(cfg.paint_key)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Auto paint on WPLACE using BLUE MARBLE colors"
    )
    parser.add_argument("--config", required=True, type=Path)
    parser.add_argument("--loop", action="store_true")
    parser.add_argument("--delay", type=float, default=0.2)
    parser.add_argument("--hotkey", default="F8")
    args = parser.parse_args()

    cfg = Config.load(args.config)

    print(f"Ready. Press {args.hotkey} to paint once.")

    def trigger() -> None:
        paint_once(cfg)

    keyboard.add_hotkey(args.hotkey, trigger)

    try:
        if args.loop:
            while True:
                paint_once(cfg)
                time.sleep(args.delay)
        else:
            keyboard.wait()
    except KeyboardInterrupt:
        return


if __name__ == "__main__":
    main()
