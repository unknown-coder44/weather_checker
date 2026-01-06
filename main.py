import sys
import os
import requests
from PyQt5.QtWidgets import (
    QApplication, QWidget, QLabel, QLineEdit, QPushButton,
    QVBoxLayout, QListWidget, QMessageBox, QHBoxLayout  # NEW
)
from PyQt5.QtCore import Qt


class WeatherApp(QWidget):
    def __init__(self):
        super().__init__()

        # --- Widgets ---
        self.city_label = QLabel("Enter city name", self)
        self.city_input = QLineEdit(self)
        self.get_weather_button = QPushButton("Get Weather", self)
        self.temperature_label = QLabel(self)
        self.emoji_label = QLabel(self)
        self.description_label = QLabel(self)

        # --- NEW: favourites state (in memory only) ---
        self.favourites = []  # max 3 cities

        # --- favourites UI ---
        self.fav_label = QLabel("Favourite Cities (max 3)", self)
        self.fav_list = QListWidget(self)
        self.add_fav_button = QPushButton("Add to Favourites", self)
        self.remove_fav_button = QPushButton("Remove Selected", self)
        self.refresh_fav_button = QPushButton("Refresh Favourites", self)

        self.initUI()

    def initUI(self):
        self.setWindowTitle("Weather App")

        vbox = QVBoxLayout()

        # Existing layout
        vbox.addWidget(self.city_label)
        vbox.addWidget(self.city_input)
        vbox.addWidget(self.get_weather_button)

        vbox.addSpacing(70)    # vertical gap after Get Weather button

        # NEW: favourites section
        vbox.addWidget(self.fav_label)
        vbox.addWidget(self.fav_list)

        fav_buttons_row = QHBoxLayout()  # NEW
        fav_buttons_row.addWidget(self.add_fav_button)
        fav_buttons_row.addWidget(self.remove_fav_button)
        fav_buttons_row.addWidget(self.refresh_fav_button)
        vbox.addLayout(fav_buttons_row)

        # Existing weather output widgets
        vbox.addWidget(self.temperature_label)
        vbox.addWidget(self.emoji_label)
        vbox.addWidget(self.description_label)

        self.setLayout(vbox)

        # Alignments
        self.city_label.setAlignment(Qt.AlignCenter)
        self.city_input.setAlignment(Qt.AlignCenter)
        self.temperature_label.setAlignment(Qt.AlignCenter)
        self.emoji_label.setAlignment(Qt.AlignCenter)
        self.description_label.setAlignment(Qt.AlignCenter)
        self.fav_label.setAlignment(Qt.AlignCenter)  # NEW

        # Object names (for stylesheet)
        self.city_label.setObjectName("city_label")
        self.city_input.setObjectName("city_input")

        self.get_weather_button.setObjectName("get_weather_button")

        self.temperature_label.setObjectName("temperature_label")
        self.emoji_label.setObjectName("emoji_label")
        self.description_label.setObjectName("description_label")

        self.fav_list.setObjectName("fav_list")  # NEW


        # Styling
        self.setStyleSheet("""
            QLabel, QPushButton{
                font-family: calibri;
            }
            QLabel#city_label{
                font-size: 40px;
                font-style: italic;
            }
            QLineEdit#city_input{
                font-size: 30px;
                min-height: 50px;
                padding: 10px;
            }
            QPushButton#get_weather_button{
                font-size: 40px;
                font-weight: bold;
                padding: 10px;
            }
            QLabel#temperature_label{
                font-size: 75px;
            }
            QLabel#emoji_label{
                font-size: 100px;
                font-family: "Apple Color Emoji";
            }
            QLabel#description_label{
                font-size: 50px;
            }
        """)

        # --- Signals ---
        self.get_weather_button.clicked.connect(self.get_weather)

        # favourites signals
        self.add_fav_button.clicked.connect(self.add_to_favourites)
        self.remove_fav_button.clicked.connect(self.remove_selected_favourite)
        self.refresh_fav_button.clicked.connect(self.refresh_favourites)

        # double click favourite to show weather
        self.fav_list.itemDoubleClicked.connect(self.show_selected_favourite_weather)

    # reusable fetch function (so we can call it from favourites too)
    def fetch_weather_data(self, city: str) -> dict:

        api_key = os.getenv("OPENWEATHER_API_KEY", "").strip()

        if not api_key:
            raise ValueError("Missing API key. Set OPENWEATHER_API_KEY environment variable.")

        city = city.strip()
        if not city:
            raise ValueError("City name cannot be empty.")

        #  units=imperial so temp comes in Fahrenheit directly
        url = "https://api.openweathermap.org/data/2.5/weather"
        params = {"q": city, "appid": api_key, "units": "imperial"}

        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()

        if data.get("cod") != 200:
            raise requests.exceptions.HTTPError(f"Unexpected response: {data}")

        return data

    def get_weather(self):
        city = self.city_input.text()

        try:
            data = self.fetch_weather_data(city)
            self.display_weather(data)

        except ValueError as e:
            self.display_error(str(e))

        except requests.exceptions.HTTPError as http_error:
            status = getattr(getattr(http_error, "response", None), "status_code", None)

            if status == 400:
                self.display_error("Bad request:\nPlease check your input")
            elif status == 401:
                self.display_error("Unauthorized:\nInvalid API key")
            elif status == 403:
                self.display_error("Forbidden:\nAccess is denied")
            elif status == 404:
                self.display_error("Not found:\nCity not found")
            elif status == 500:
                self.display_error("Internal Server Error:\nPlease try again later")
            elif status == 502:
                self.display_error("Bad Gateway:\nInvalid response from the server")
            elif status == 503:
                self.display_error("Service Unavailable:\nServer is down")
            elif status == 504:
                self.display_error("Gateway Timeout:\nNo response from the server")
            else:
                self.display_error(f"HTTP error occurred:\n{http_error}")

        except requests.exceptions.ConnectionError:
            self.display_error("Connection Error:\nCheck your internet connection")
        except requests.exceptions.Timeout:
            self.display_error("Timeout Error:\nThe request timed out")
        except requests.exceptions.TooManyRedirects:
            self.display_error("Too many Redirects:\nCheck the URL")
        except requests.exceptions.RequestException as req_error:
            self.display_error(f"Request Error:\n{req_error}")

    # NEW: add current city to favourites (max 3)
    def add_to_favourites(self):
        city = self.city_input.text().strip()
        if not city:
            QMessageBox.information(self, "Add Favourite", "Please enter a city name first.")
            return

        # Enforce max 3
        if len(self.favourites) >= 3:
            QMessageBox.warning(self, "Favourites Full", "You can only have 3 favourite cities.")
            return

        # Avoid duplicates (case-insensitive)
        if city.lower() in (c.lower() for c in self.favourites):
            QMessageBox.information(self, "Already Added", "That city is already in favourites.")
            return

        # Validate city by fetching once
        try:
            data = self.fetch_weather_data(city)
            canonical_city = data.get("name", city)  # use API canonical name
            self.favourites.append(canonical_city)
            self.refresh_favourites()
            QMessageBox.information(self, "Added", f"Added to favourites: {canonical_city}")
        except Exception as e:
            QMessageBox.warning(self, "Error", f"Could not add city:\n{e}")

    # NEW: remove selected favourite
    def remove_selected_favourite(self):
        row = self.fav_list.currentRow()
        if row < 0:
            QMessageBox.information(self, "Remove Favourite", "Select a city to remove.")
            return

        removed_city = self.favourites.pop(row)
        self.refresh_favourites()
        QMessageBox.information(self, "Removed", f"Removed: {removed_city}")

    # NEW: refresh favourites list with latest weather details
    def refresh_favourites(self):
        self.fav_list.clear()

        for city in self.favourites:
            try:
                data = self.fetch_weather_data(city)
                temp_f = data["main"]["temp"]
                desc = data["weather"][0]["description"]
                display_text = f"{data.get('name', city)} — {temp_f:.0f}°F — {desc}"
            except Exception as e:
                display_text = f"{city} — (error: {e})"

            self.fav_list.addItem(display_text)

    # NEW: double click favourite to show weather in main display
    def show_selected_favourite_weather(self):
        row = self.fav_list.currentRow()
        if row < 0:
            return

        city = self.favourites[row]
        self.city_input.setText(city)
        self.get_weather()

    def display_error(self, message):
        self.temperature_label.setStyleSheet("font-size: 30px;")
        self.temperature_label.setText(message)
        self.emoji_label.clear()
        self.description_label.clear()

    def display_weather(self, data):
        self.temperature_label.setStyleSheet("font-size: 75px;")

        # CHANGED: because units=imperial, temp is already Fahrenheit
        temperature_f = data["main"]["temp"]
        weather_id = data["weather"][0]["id"]
        weather_description = data["weather"][0]["description"]

        self.temperature_label.setText(f"{temperature_f:.0f}°F")
        self.emoji_label.setText(self.get_weather_emoji(weather_id))
        self.description_label.setText(weather_description)

    @staticmethod
    def get_weather_emoji(weather_id):
        if 200 <= weather_id <= 232:
            return "⛈️"
        elif 300 <= weather_id <= 321:
            return "🌦️"
        elif 500 <= weather_id <= 531:
            return "🌧️"
        elif 600 <= weather_id <= 622:
            return "❄️"
        elif 701 <= weather_id <= 741:
            return "🌫️"
        elif weather_id == 762:
            return "🌋"
        elif weather_id == 771:
            return "💨"
        elif weather_id == 781:
            return "🌪️"
        elif weather_id == 800:
            return "☀️"
        elif 801 <= weather_id <= 804:
            return "☁"
        else:
            return ""


if __name__ == "__main__":
    app = QApplication(sys.argv)
    weather_app = WeatherApp()
    weather_app.show()
    sys.exit(app.exec_())
