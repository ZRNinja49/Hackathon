#Calci
def calculator(expression):
    try:
        allowed = "0123456789+-*/(). "

        if not all(char in allowed for char in expression):
            return "Invalid mathematical expression."

        result = eval(expression, {"__builtins__": None}, {})

        return str(result)

    except Exception:
        return "Could not calculate the expression."


#Weather

import requests

def weather_tool(latitude, longitude):
    try:
        url = "https://api.open-meteo.com/v1/forecast"

        params = {
            "latitude": latitude,
            "longitude": longitude,
            "current": "temperature_2m,relative_humidity_2m,wind_speed_10m"
        }

        response = requests.get(url, params=params, timeout=10)

        if response.status_code != 200:
            return "Weather service is currently unavailable."

        data = response.json()

        current = data.get("current", {})

        temperature = current.get("temperature_2m")
        humidity = current.get("relative_humidity_2m")
        wind = current.get("wind_speed_10m")

        return {
            "temperature": temperature,
            "humidity": humidity,
            "wind_speed": wind
        }

    except requests.RequestException:
        return "Could not connect to the weather service."

    except Exception:
        return "Could not retrieve weather information."


#word/text utility

def text_tool(text, operation):
    try:
        if operation == "word_count":
            return {
                "word_count": len(text.split())
            }

        elif operation == "character_count":
            return {
                "character_count": len(text)
            }

        elif operation == "uppercase":
            return text.upper()

        elif operation == "lowercase":
            return text.lower()

        elif operation == "reverse":
            return text[::-1]

        else:
            return "Unknown text operation."

    except Exception:
        return "Could not process the text."


#wikipideia
def wikipedia_tool(topic):
    try:
        url = "https://en.wikipedia.org/api/rest_v1/page/summary/" + topic.replace(" ", "_")

        response = requests.get(url, timeout=10)

        if response.status_code != 200:
            return "Wikipedia article not found."

        data = response.json()

        return data.get(
            "extract",
            "No summary available."
        )

    except requests.RequestException:
        return "Could not connect to Wikipedia."

    except Exception:
        return "Could not retrieve Wikipedia information."