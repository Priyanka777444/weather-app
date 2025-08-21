import os
import requests
from colorama import init, Fore
import geocoder
from datetime import datetime
from collections import defaultdict
import matplotlib.pyplot as plt   # 📊 Import matplotlib
from dotenv import load_dotenv

# 🟢 Initialize colorama
print(Fore.BLUE + "🌦️ Welcome to the Weather App!.\n Let me know for which city , i can help you with.") 
init(autoreset=True)

load_dotenv()
API_KEY = os.getenv("OPENWEATHER_API_KEY")
BASE_URL = "http://api.openweathermap.org/data/2.5/weather"
FORECAST_URL = "https://api.openweathermap.org/data/2.5/forecast"

print("API KEY loaded:", API_KEY[:5] + "*****")

# ---------------------- CORE FUNCTIONS ---------------------- #
def get_weather(city):
    
    """Fetch current weather data for a city."""
    params = {"q": city, "appid": API_KEY, "units": "metric"}
    response = requests.get(BASE_URL, params=params)
    return response.json(), response.status_code


def show_weather(city):
    """Display current weather details with advice."""
    data, status = get_weather(city)

    if status == 200:
        print(Fore.YELLOW + f"\n📍 Weather in {city.title()}:")
        print(Fore.CYAN + f"🌡️ Temperature: {data['main']['temp']} °C")
        print(f"🤒 Feels like: {data['main']['feels_like']} °C")
        print(f"💧 Humidity: {data['main']['humidity']}%")
        print(f"🌥️ Condition: {data['weather'][0]['description'].title()}")

        give_advice(data)
        print(Fore.YELLOW + "-" * 40)

    else:
        print(Fore.RED + f"❌ Could not get weather for {city}. Please check the name.")


def give_advice(data):
    """Provide advice based on temperature and conditions."""
    temp = data['main']['temp']
    condition = data['weather'][0]['description'].lower()

    if temp < 15:
        print(Fore.BLUE + "🧥 It's chilly! Wear warm clothes.")
    elif temp > 35:
        print(Fore.RED + "🥵 It's hot! Stay hydrated.")
    elif "rain" in condition:
        print(Fore.CYAN + "☔ Don't forget your umbrella!")
    elif "clear" in condition:
        print(Fore.YELLOW + "😎 It's a sunny day! Enjoy!")
    else:
        print(Fore.GREEN + "✨ Have a nice day!")


def get_forecast(city):
    """Fetch 5-day forecast data for a city."""
    params = {"q": city, "appid": API_KEY, "units": "metric"}
    response = requests.get(FORECAST_URL, params=params)
    return response.json(), response.status_code


def show_forecast(city):
    """Display 5-day weather forecast and plot temperature chart."""
    data, status = get_forecast(city)

    if status != 200:
        print(Fore.RED + f"❌ Could not fetch forecast for {city}")
        return

    print(Fore.GREEN + f"\n📅 5-Day Forecast for {city.title()}:")

    grouped = defaultdict(list)
    for item in data["list"]:
        date = item["dt_txt"].split(" ")[0]
        grouped[date].append(item)

    dates, temps = [], []

    for count, (date, items) in enumerate(grouped.items(), start=1):
        midday_data = next((x for x in items if "12:00:00" in x["dt_txt"]), items[0])

        temp = midday_data["main"]["temp"]
        desc = midday_data["weather"][0]["description"].title()
        day_name = datetime.strptime(date, "%Y-%m-%d").strftime("%A")

        print(Fore.YELLOW + f"\n📅 {date} ({day_name})")
        print(Fore.CYAN + f"🌡️ Temp: {temp}°C")
        print(Fore.LIGHTMAGENTA_EX + f"🌤️ Condition: {desc}")

        dates.append(day_name)
        temps.append(temp)

        if count == 5:
            break

    # 📊 Plot the temperature trend
    plt.figure(figsize=(8, 4))
    plt.plot(dates, temps, marker="o", linestyle="-", linewidth=2)
    plt.title(f"5-Day Temperature Trend for {city.title()}")
    plt.xlabel("Day")
    plt.ylabel("Temperature (°C)")
    plt.grid(True, linestyle="--", alpha=0.6)
    plt.show()


def detect_city():
    """Auto-detect user’s city using IP."""
    g = geocoder.ip("me")
    return g.city if g.city else None


# ---------------------- MAIN APP ---------------------- #
def run_weather_app():
    print(Fore.BLUE + "🌦️ Welcome to the Weather App!")
    print("Type 'exit' to quit.\n")

    while True:
        city_input = input(
            Fore.YELLOW + "Enter city name(s) (comma-separated, 'auto' for detection, 'exit' to quit): "
        ).strip()

        if city_input.lower() == "exit":
            print(Fore.GREEN + "👋 Exiting the app. Stay safe!")
            break

        if city_input.lower() == "auto":
            auto_city = detect_city()
            if auto_city:
                print(Fore.MAGENTA + f"📡 Auto-detected location: {auto_city}")
                cities = [auto_city]
            else:
                print(Fore.RED + "❌ Could not detect your location.")
                continue
        else:
            cities = [c.strip() for c in city_input.split(",") if c.strip()]

        for city in cities:
            show_weather(city)
            show_forecast(city)


# ---------------------- START APP ---------------------- #
if __name__ == "__main__":
    run_weather_app()
