import os
import sys
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
import requests
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("OPENWEATHER_KEY")
CURRENT_URL = "https://api.openweathermap.org/data/2.5/weather"
FORECAST_URL = "https://api.openweathermap.org/data/2.5/forecast"
CACHE_SECONDS = 600
cache = {}


def fetch_json(url, city):
    """Request JSON weather data and return (data, error_message)."""
    if not API_KEY:
        return None, "API key missing. Add OPENWEATHER_KEY to your .env file."

    cache_key = (url, city.strip().lower())
    now = datetime.now().timestamp()
    if cache_key in cache:
        saved_time, saved_data = cache[cache_key]
        if now - saved_time < CACHE_SECONDS:
            return saved_data, None

    try:
        response = requests.get(
            url,
            params={"q": city, "appid": API_KEY, "units": "metric"},
            timeout=10
        )
    except requests.exceptions.RequestException:
        return None, "Network problem. Check your internet connection and try again."

    if response.status_code == 404:
        return None, f"City '{city}' was not found. Check the spelling."
    if response.status_code == 401:
        return None, "API key is invalid or not active yet. Check your key and try again later."
    if response.status_code == 429:
        return None, "API request limit reached. Please wait and try again."
    if response.status_code != 200:
        return None, f"Weather service error (HTTP {response.status_code})."

    try:
        data = response.json()
    except ValueError:
        return None, "The weather service returned an unreadable response."

    cache[cache_key] = (now, data)
    return data, None


def get_weather(city):
    return fetch_json(CURRENT_URL, city)


def get_forecast(city):
    return fetch_json(FORECAST_URL, city)


def forecast_rows(data):
    """Choose one forecast near midday for each date."""
    by_date = {}
    for item in data.get("list", []):
        date_text = item.get("dt_txt", "")
        if not date_text:
            continue
        date_key = date_text.split(" ")[0]
        hour = int(date_text[11:13])
        if date_key not in by_date:
            by_date[date_key] = item
        else:
            old_hour = int(by_date[date_key].get("dt_txt", "00:00")[-8:-6])
            if abs(hour - 12) < abs(old_hour - 12):
                by_date[date_key] = item
    return list(by_date.values())[:5]


def display_weather():
    city = city_entry.get().strip()
    if not city:
        messagebox.showwarning("Missing city", "Please enter a city name.")
        return

    search_button.config(state="disabled", text="Loading...")
    root.update_idletasks()

    current, error = get_weather(city)
    if error:
        search_button.config(state="normal", text="Get Weather")
        messagebox.showerror("Weather error", error)
        return

    try:
        name = current.get("name", city)
        country = current.get("sys", {}).get("country", "")
        main = current.get("main", {})
        description = current.get("weather", [{}])[0].get("description", "N/A").title()
        temperature = main.get("temp", "N/A")
        feels_like = main.get("feels_like", "N/A")
        humidity = main.get("humidity", "N/A")
        wind = current.get("wind", {}).get("speed", "N/A")

        place_label.config(text=f"{name}, {country}")
        temp_label.config(text=f"{temperature}°C")
        desc_label.config(text=description)
        details_label.config(
            text=f"Feels like: {feels_like}°C     Humidity: {humidity}%     Wind: {wind} m/s"
        )
    except (KeyError, IndexError, TypeError):
        search_button.config(state="normal", text="Get Weather")
        messagebox.showerror("Data error", "Some weather details were missing in the API response.")
        return

    forecast_data, forecast_error = get_forecast(city)
    for row in forecast_tree.get_children():
        forecast_tree.delete(row)

    if forecast_error:
        forecast_status.config(text=f"Forecast unavailable: {forecast_error}")
    else:
        forecast_status.config(text="5-day forecast (one reading per day)")
        for item in forecast_rows(forecast_data):
            date_value = item.get("dt_txt", "").split(" ")[0]
            temp_value = item.get("main", {}).get("temp", "N/A")
            desc_value = item.get("weather", [{}])[0].get("description", "N/A").title()
            forecast_tree.insert("", "end", values=(date_value, f"{temp_value}°C", desc_value))

    updated_label.config(text="Updated: " + datetime.now().strftime("%d %b %Y, %I:%M %p"))
    search_button.config(state="normal", text="Get Weather")


def run_cli():
    print("\\nWEATHER APP - LIVE OPENWEATHER API")
    print("---------------------------------")
    if not API_KEY:
        print("API key missing. Add OPENWEATHER_KEY to your .env file.")
        return
    while True:
        city = input("\\nEnter city (press Enter to quit): ").strip()
        if not city:
            print("Goodbye!")
            break
        current, error = get_weather(city)
        if error:
            print(error)
            continue
        main = current.get("main", {})
        description = current.get("weather", [{}])[0].get("description", "N/A")
        print(f"\\n{current.get('name', city)}")
        print(f"Temperature : {main.get('temp', 'N/A')} °C")
        print(f"Humidity    : {main.get('humidity', 'N/A')}%")
        print(f"Condition   : {description.title()}")
        print(f"Wind speed  : {current.get('wind', {}).get('speed', 'N/A')} m/s")
        forecast, forecast_error = get_forecast(city)
        if forecast_error:
            print("Forecast:", forecast_error)
        else:
            print("\\n5-DAY FORECAST")
            print("Date         Temperature   Condition")
            for item in forecast_rows(forecast):
                print(
                    f"{item.get('dt_txt', '')[:10]}   "
                    f"{item.get('main', {}).get('temp', 'N/A')} °C       "
                    f"{item.get('weather', [{}])[0].get('description', 'N/A').title()}"
                )


if __name__ == "__main__" and "--cli" in sys.argv:
    run_cli()
else:
    root = tk.Tk()
    root.title("Live Weather App")
    root.geometry("720x650")
    root.minsize(620, 560)
    root.configure(bg="#101827")

    style = ttk.Style()
    style.theme_use("clam")
    style.configure(
        "Treeview", background="#1e293b", foreground="#f8fafc",
        fieldbackground="#1e293b", rowheight=30, borderwidth=0
    )
    style.configure(
        "Treeview.Heading", background="#2563eb", foreground="white",
        font=("Arial", 10, "bold")
    )

    title = tk.Label(
        root, text="☀  LIVE WEATHER", font=("Arial", 24, "bold"),
        bg="#101827", fg="white"
    )
    title.pack(pady=(25, 5))
    subtitle = tk.Label(
        root, text="Real-time weather and 5-day forecast",
        font=("Arial", 11), bg="#101827", fg="#cbd5e1"
    )
    subtitle.pack(pady=(0, 20))

    search_frame = tk.Frame(root, bg="#101827")
    search_frame.pack(pady=5)
    city_entry = tk.Entry(
        search_frame, width=30, font=("Arial", 13),
        bg="#f8fafc", fg="#111827", relief="flat"
    )
    city_entry.pack(side="left", ipady=9, padx=8)
    city_entry.insert(0, "Chennai")
    search_button = tk.Button(
        search_frame, text="Get Weather", command=display_weather,
        font=("Arial", 11, "bold"), bg="#2563eb", fg="white",
        activebackground="#1d4ed8", activeforeground="white",
        relief="flat", padx=18, pady=9, cursor="hand2"
    )
    search_button.pack(side="left")

    card = tk.Frame(root, bg="#1e293b", padx=20, pady=18)
    card.pack(fill="x", padx=35, pady=20)
    place_label = tk.Label(card, text="Enter a city", font=("Arial", 18, "bold"),
                           bg="#1e293b", fg="white")
    place_label.pack()
    temp_label = tk.Label(card, text="--°C", font=("Arial", 42, "bold"),
                          bg="#1e293b", fg="#60a5fa")
    temp_label.pack(pady=3)
    desc_label = tk.Label(card, text="Weather condition will appear here",
                          font=("Arial", 14), bg="#1e293b", fg="#e2e8f0")
    desc_label.pack()
    details_label = tk.Label(card, text="Feels like: --   Humidity: --   Wind: --",
                             font=("Arial", 10), bg="#1e293b", fg="#cbd5e1")
    details_label.pack(pady=(12, 2))

    forecast_status = tk.Label(root, text="5-day forecast",
                               font=("Arial", 13, "bold"),
                               bg="#101827", fg="white")
    forecast_status.pack(pady=(8, 8))
    forecast_tree = ttk.Treeview(
        root, columns=("date", "temp", "condition"),
        show="headings", height=5
    )
    forecast_tree.heading("date", text="DATE")
    forecast_tree.heading("temp", text="TEMPERATURE")
    forecast_tree.heading("condition", text="CONDITION")
    forecast_tree.column("date", width=150, anchor="center")
    forecast_tree.column("temp", width=150, anchor="center")
    forecast_tree.column("condition", width=300, anchor="center")
    forecast_tree.pack(fill="x", padx=35)

    updated_label = tk.Label(root, text="",
                             font=("Arial", 9), bg="#101827", fg="#94a3b8")
    updated_label.pack(pady=12)
    footer = tk.Label(
        root, text="InternCircle • Project 05 • Python Programming",
        font=("Arial", 9), bg="#101827", fg="#64748b"
    )
    footer.pack(side="bottom", pady=15)

    city_entry.bind("<Return>", lambda event: display_weather())
    root.mainloop()
