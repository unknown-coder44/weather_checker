# Weather App (PyQt5 + OpenWeather)

This is a simple desktop Weather App built with Python and PyQt5.  
It lets you search the current weather for any city using the OpenWeather API, and it also allows you to maintain a small favourites list.

## Features
- Search current weather by city name
- Displays temperature, weather description, and an emoji icon based on conditions
- Add up to **3 favourite cities**
- Remove a favourite city and add a new one (keeps the limit of 3)
- Refresh favourites to see the latest weather
- Double click a favourite city to load its weather

## Tech Stack
- Python
- PyQt5 (GUI)
- OpenWeather API
- requests

## Setup and Run

### 1) Install dependencies
```bash
pip install PyQt5 requests
