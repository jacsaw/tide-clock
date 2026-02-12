import wifi
import socketpool
import ssl
import adafruit_requests
import time
import rtc
import json
import board
import neopixel

# Load WiFi credentials from secrets.py
try:
    from secrets import secrets
except ImportError:
    print("WiFi secrets are kept in secrets.py, please add them there!")
    raise

# NeoPixel Configuration
PIXEL_PIN = board.D6  # Change to your data pin
NUM_ROWS = 8
NUM_COLS = 24  # 24 hours
NUM_PIXELS = NUM_ROWS * NUM_COLS  # 192 pixels
BRIGHTNESS = 0.3

# Initialize NeoPixels
pixels = neopixel.NeoPixel(
    PIXEL_PIN,
    NUM_PIXELS,
    brightness=BRIGHTNESS,
    auto_write=False
)

# NOAA Station ID
STATION_ID = "8518934"  # Beacon / Fishkill

# Color definitions
COLOR_TIDE = (0, 150, 255)    # Cyan blue for tide
COLOR_CURRENT = (255, 80, 0)  # Bright orange for current hour
COLOR_OFF = (0, 0, 0)         # Off

def pixel_index(col, row):
    """
    Convert (column, row) coordinates to linear pixel index.
    Assumes column-major serpentine wiring:
    - Each column represents 1 hour (0-23)
    - Each row represents height (0-7, where 0 is bottom, 7 is top)
    - Columns alternate direction (serpentine/zigzag pattern)

    Column 0: bottom-to-top (pixels 0-7)
    Column 1: top-to-bottom (pixels 8-15)
    Column 2: bottom-to-top (pixels 16-23)
    etc.
    """
    if col % 2 == 0:
        # Even columns: bottom to top
        index = col * NUM_ROWS + row
    else:
        # Odd columns: top to bottom (reverse)
        index = col * NUM_ROWS + (NUM_ROWS - 1 - row)
    return index

def scale_tide_to_row(height, min_height, max_height):
    """
    Scale a tide height value to a row number (0-7).
    Creates a dynamic scale based on the day's min/max tide heights.

    Args:
        height: Current tide height in feet
        min_height: Minimum tide height for the day
        max_height: Maximum tide height for the day

    Returns:
        Row number (0-7) where 0 is bottom and 7 is top
    """
    if max_height == min_height:
        return NUM_ROWS // 2  # Middle row if no variation

    # Normalize to 0-1 range
    normalized = (height - min_height) / (max_height - min_height)

    # Scale to 0-(NUM_ROWS-1) and round
    row = int(normalized * (NUM_ROWS - 1) + 0.5)

    # Clamp to valid range
    return max(0, min(NUM_ROWS - 1, row))

def clear_pixels():
    """Turn off all pixels."""
    pixels.fill(COLOR_OFF)
    pixels.show()

def draw_tide_graph(tide_heights, current_hour=None):
    """
    Draw the tide graph on the NeoPixel matrix.

    Args:
        tide_heights: List of (hour, height, scaled_row) tuples
        current_hour: The current hour (0-23) to highlight, or None
    """
    clear_pixels()

    for hour, height, row in tide_heights:
        if 0 <= hour < NUM_COLS and 0 <= row < NUM_ROWS:
            # Light up only the pixel at the tide height
            idx = pixel_index(hour, row)

            # Use different color for current hour
            if current_hour is not None and hour == current_hour:
                pixels[idx] = COLOR_CURRENT
            else:
                pixels[idx] = COLOR_TIDE

    pixels.show()

print("=" * 40)
print("NOAA Tide Clock - NeoPixel Display")
print(f"Station: {STATION_ID}")
print(f"Matrix: {NUM_ROWS} rows x {NUM_COLS} cols = {NUM_PIXELS} pixels")
print("=" * 40)

# Connect to WiFi
print(f"\nConnecting to {secrets['ssid']}...")
wifi.radio.connect(secrets["ssid"], secrets["password"])
print(f"Connected! IP: {wifi.radio.ipv4_address}")

# Set up socket pool and SSL context for HTTPS
pool = socketpool.SocketPool(wifi.radio)
ssl_context = ssl.create_default_context()
requests = adafruit_requests.Session(pool, ssl_context)

# Get current date in YYYYMMDD format
# Note: RTC needs to be set via NTP or manually for accurate date
r = rtc.RTC()
current_time = r.datetime
year = current_time.tm_year
month = current_time.tm_mon
day = current_time.tm_mday

# Format date as YYYYMMDD
current_date = f"{year:04d}{month:02d}{day:02d}"
print(f"\nFetching tide data for date: {current_date}")

# Build NOAA API URL
# interval=h gives hourly predictions (1 data point per hour)
base_url = "https://api.tidesandcurrents.noaa.gov/api/prod/datagetter"
params = {
    "product": "predictions",
    "station": STATION_ID,
    "begin_date": current_date,
    "end_date": current_date,
    "datum": "MLLW",
    "time_zone": "lst_ldt",
    "units": "english",
    "interval": "h",  # h = hourly (1 data point per hour)
    "format": "json"
}

# Build query string
query_params = "&".join([f"{key}={value}" for key, value in params.items()])
url = f"{base_url}?{query_params}"

print(f"\nFetching from NOAA API...")
print(f"URL: {url}\n")

try:
    # Fetch tide data
    response = requests.get(url)

    if response.status_code == 200:
        data = response.json()
        predictions = data.get("predictions", [])

        print(f"Successfully retrieved {len(predictions)} hourly predictions:\n")

        if len(predictions) == 0:
            print("No predictions received!")
        else:
            # Extract heights and parse timestamps
            heights = []
            hours = []

            for i, prediction in enumerate(predictions):
                timestamp = prediction.get("t", "")
                height_str = prediction.get("v", "0")
                height = float(height_str)
                heights.append(height)

                # Extract hour from timestamp (format: "YYYY-MM-DD HH:MM")
                if len(timestamp) >= 13:
                    hour = int(timestamp[11:13])
                else:
                    hour = i  # Fallback to index

                hours.append(hour)

            # Find min and max heights for dynamic scaling
            min_height = min(heights)
            max_height = max(heights)

            print(f"Height range: {min_height:.2f} ft to {max_height:.2f} ft")
            print(f"Dynamic scale: {NUM_ROWS} rows")
            print()

            # Scale heights to rows and prepare data for display
            tide_data = []
            print("-" * 70)
            print(f"{'Time':<20} {'Height (ft)':<15} {'Row':<10} {'Hour Col':<10}")
            print("-" * 70)

            for i, prediction in enumerate(predictions):
                timestamp = prediction.get("t", "N/A")
                height = heights[i]
                hour = hours[i]
                row = scale_tide_to_row(height, min_height, max_height)

                tide_data.append((hour, height, row))
                print(f"{timestamp:<20} {height:<15.2f} {row:<10} {hour:<10}")

            print("-" * 70)
            print(f"\nTotal data points: {len(predictions)}")

            # Get current hour for highlighting
            current_time = rtc.RTC().datetime
            current_hour = current_time.tm_hour
            print(f"\nCurrent hour: {current_hour:02d}:00")

            # Draw the tide graph on NeoPixels
            print("Drawing tide graph on NeoPixel matrix...")
            draw_tide_graph(tide_data, current_hour=current_hour)
            print(f"Display updated! (Current hour {current_hour} highlighted in orange)")

    else:
        print(f"Error: HTTP {response.status_code}")
        print(f"Response: {response.text}")

except Exception as e:
    print(f"Error fetching tide data: {e}")
    import traceback
    traceback.print_exception(e)

finally:
    # Close the response
    if 'response' in locals():
        response.close()

print("\nTide clock display active!")
