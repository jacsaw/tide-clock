import requests 
import json
import matplotlib.pyplot as plt

# url="https://api.tidesandcurrents.noaa.gov/api/prod/datagetter?product=predictions&station=8518934&begin_date=20260118&end_date=20260120&datum=MLLW&time_zone=lst_ldt&units=english&interval=6&format=json" 
# data=requests.get(url)
# check api connection
# print(data.status_code)
# print(json.dumps(data.json(),indent=4))

import requests
from datetime import datetime

import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np

url = "https://api.tidesandcurrents.noaa.gov/api/prod/datagetter"
params = {
    "product": "predictions",
    "station": "8518934",     # Beacon / Fishkill
    "date": "today",
    "datum": "MLLW",
    "time_zone": "lst_ldt",
    "units": "english",
    "interval": "6",
    "format": "json",
}

# 1) Fetch NOAA predictions
response = requests.get(url, params=params)
response.raise_for_status()
tidepredictions = response.json()["predictions"]

# print(json.dumps(tidepredictions, indent=4))

# times = [datetime.strptime(p["t"], "%Y-%m-%d %H:%M") for p in ptidepredictions]
# heights = np.array([float(p["v"]) for p in tidepredictions], dtype=float)

times = []
heights = []

for p in tidepredictions:
    times.append(datetime.strptime(p["t"], "%Y-%m-%d %H:%M"))
    heights.append(float(p["v"]))

t0 = times[0]
hours = [(t - t0).total_seconds() / 3600 for t in times]

# Current-time dot
now = datetime.now()

now_hour = now.hour
now_height = heights[now_hour*10]

# for i in range(0,len(heights)):
#     print(i, heights[i])

def scope_style(ax):
    bg = "#050b14"
    cyan = "#00b7ff"
    green = "#34ff5a"
    orange = "#ff4d2e"
    text_green = "#a8ff8a"

    ax.set_facecolor(bg)
    ax.figure.set_facecolor(bg)

    for spine in ax.spines.values():
        spine.set_color(cyan)
        spine.set_linewidth(2.2)

    ax.tick_params(axis="x", colors=cyan, labelsize=14, length=0, pad=12)
    ax.tick_params(axis="y", colors=cyan, labelsize=12, length=0, pad=8)

    ax.grid(True, which="major", color=cyan, linewidth=1.6, alpha=0.85)
    ax.grid(True, which="minor", color=cyan, linewidth=1.2, alpha=0.65, linestyle=(0, (2, 3)))

    ax.xaxis.set_minor_locator(mticker.AutoMinorLocator(4))
    ax.yaxis.set_minor_locator(mticker.AutoMinorLocator(2))

    return {"green": green, "orange": orange, "text_green": text_green, "cyan": cyan}

# ----------------------------
# 3) Plot curve + "now" dot
# ----------------------------
fig, ax = plt.subplots(figsize=(9, 3.6), dpi=160)
colors = scope_style(ax)

# # Tide curve from NOAA
ax.plot(hours, heights, color=colors["green"], linewidth=3.0, solid_capstyle="round")

ax.scatter([now_hour], [now_height], s=140, color=colors["orange"], alpha=0.15, zorder=5)
ax.scatter([now_hour], [now_height], s=45, color=colors["orange"], zorder=6)

ax.text(.5, .98, f"Tide @ Station ID: {params['station']}", transform=ax.transAxes,
    ha="center", va="top", color=colors["text_green"], fontsize=13, family="monospace")
# HUD text (date left, time right)
ax.text(0.01, 0.98, now.strftime("%Y-%m-%d"), transform=ax.transAxes,
        ha="left", va="top", color=colors["text_green"], fontsize=12, family="monospace")
ax.text(0.99, 0.98, now.strftime("%H:%M:%S"), transform=ax.transAxes,
        ha="right", va="top", color=colors["text_green"], fontsize=12, family="monospace")


# plt.figure(figsize=(10, 4))
# # plt.plot(hours, heights)
# plt.xlabel("Hours since start of day")
# plt.ylabel("Tide height (feet, MLLW)")
# plt.title("Beacon / Fishkill Tide — 24 Hours")
# plt.grid(True)
plt.show()

# # Convert timestamps to "hours since start of day"
# t0 = times[0]
# hours = np.array([(t - t0).total_seconds() / 3600 for t in times], dtype=float)

# # ----------------------------
# # 2) Scope-style plot helpers
# # ----------------------------
# def scope_style(ax):
#     bg = "#050b14"
#     cyan = "#00b7ff"
#     green = "#34ff5a"
#     orange = "#ff4d2e"
#     text_green = "#a8ff8a"

#     ax.set_facecolor(bg)
#     ax.figure.set_facecolor(bg)

#     for spine in ax.spines.values():
#         spine.set_color(cyan)
#         spine.set_linewidth(2.2)

#     ax.tick_params(axis="x", colors=cyan, labelsize=14, length=0, pad=12)
#     ax.tick_params(axis="y", colors=cyan, labelsize=12, length=0, pad=8)

#     ax.grid(True, which="major", color=cyan, linewidth=1.6, alpha=0.85)
#     ax.grid(True, which="minor", color=cyan, linewidth=1.2, alpha=0.65, linestyle=(0, (2, 3)))

#     ax.xaxis.set_minor_locator(mticker.AutoMinorLocator(4))
#     ax.yaxis.set_minor_locator(mticker.AutoMinorLocator(2))

#     return {"green": green, "orange": orange, "text_green": text_green, "cyan": cyan}

# # ----------------------------
# # 3) Plot curve + "now" dot
# # ----------------------------
# fig, ax = plt.subplots(figsize=(9, 3.6), dpi=160)
# colors = scope_style(ax)

# # Tide curve from NOAA
# ax.plot(hours, heights, color=colors["green"], linewidth=3.0, solid_capstyle="round")

# # Current-time dot
# now = datetime.now()

# # Compute current hour since today's start (same reference as the curve)
# start_of_day = datetime(now.year, now.month, now.day)
# now_hour = (now - start_of_day).total_seconds() / 3600

# # If NOAA data starts at midnight local, this matches.
# # If your request ever returns a different t0, you can instead use: now_hour = (now - t0).total_seconds()/3600
# # but "start of day" is usually what you want for a 0..24 display.

# now_height = np.interp(now_hour, hours, heights)

# # Glow + dot (optional glow)
# ax.scatter([now_hour], [now_height], s=140, color=colors["orange"], alpha=0.15, zorder=5)
# ax.scatter([now_hour], [now_height], s=45, color=colors["orange"], zorder=6)

# # X axis ticks like the photo
# ax.set_xlim(0, 24)
# ax.set_xticks([6, 12, 18])
# ax.set_xticklabels(["06:00", "12:00", "18:00"])

# # Y





# import matplotlib.pyplot as plt
# import matplotlib.ticker as mticker
# import numpy as np

# def scope_style(ax):
#     bg = "#050b14"        # very dark blue/black
#     cyan = "#00b7ff"      # bright grid/frame
#     green = "#34ff5a"     # neon curve
#     orange = "#ff4d2e"    # marker
#     text_green = "#a8ff8a"

#     ax.set_facecolor(bg)

#     # Frame/spines
#     for spine in ax.spines.values():
#         spine.set_color(cyan)
#         spine.set_linewidth(2.2)

#     # Ticks
#     ax.tick_params(axis="x", colors=cyan, labelsize=14, length=0, pad=12)
#     ax.tick_params(axis="y", colors=cyan, labelsize=12, length=0)

#     # Grid: major solid, minor dotted
#     ax.grid(True, which="major", color=cyan, linewidth=1.6, alpha=0.85)
#     ax.grid(True, which="minor", color=cyan, linewidth=1.2, alpha=0.65, linestyle=(0, (2, 3)))

#     # Minor tick locators to create the dotted sub-grid
#     ax.xaxis.set_minor_locator(mticker.AutoMinorLocator(4))
#     ax.yaxis.set_minor_locator(mticker.AutoMinorLocator(2))

#     # Optional: hide y labels if you want the “instrument” look
#     # ax.set_yticklabels([])

#     return {"green": green, "orange": orange, "text_green": text_green, "cyan": cyan}


# # --- Example usage with your tide data ---
# # Assume you already have:
# #   hours: list/array from 0..24
# #   heights: list/array of tide heights (ft)
# #   (optional) now_hour, now_height for the marker dot

# # Demo placeholders (remove if you have real data)
# hours = np.linspace(0, 24, 241)
# heights = 2.5 + 1.2*np.sin(2*np.pi*(hours-2)/12.42) + 0.3*np.sin(2*np.pi*(hours)/24)

# fig, ax = plt.subplots(figsize=(9, 3.6), dpi=160)

# colors = scope_style(ax)

# # Plot the curve
# ax.plot(hours, heights, color=colors["green"], linewidth=3.0, solid_capstyle="round")

# # Marker dot (pick your “current time” point)
# now_hour = 14.18
# now_height = np.interp(now_hour, hours, heights)
# ax.scatter([now_hour], [now_height], s=45, color=colors["orange"], zorder=5)

# # X axis ticks like the photo
# ax.set_xlim(0, 24)
# ax.set_xticks([6, 12, 18])
# ax.set_xticklabels(["06:00", "12:00", "18:00"])

# # Keep y scale but make it feel like a screen
# ymin, ymax = min(heights), max(heights)
# pad = 0.25 * (ymax - ymin)
# ax.set_ylim(ymin - pad, ymax + pad)

# # HUD text (date left, time right)
# ax.text(0.01, 0.98, "2019-04-14", transform=ax.transAxes,
#         ha="left", va="top", color=colors["text_green"], fontsize=12, family="monospace")
# ax.text(0.99, 0.98, "14:11:09", transform=ax.transAxes,
#         ha="right", va="top", color=colors["text_green"], fontsize=12, family="monospace")

# # Tight layout with a bit of breathing room like a display bezel
# plt.tight_layout(pad=0.6)
# plt.show()


