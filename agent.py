import os
import requests
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.tools import tool
from langgraph.prebuilt import create_react_agent
from langchain_community.tools import DuckDuckGoSearchRun

# 1. Load your .env file
load_dotenv()

# 2. Define the Custom Weather Tool
@tool
def get_current_weather(location: str) -> str:
    """
    Fetches the current weather, temperature, and wind speed for a given city or location.
    Use this tool whenever the user asks about the weather anywhere in the world.
    
    Args:
        location: The name of the city, town, or country (e.g., 'London', 'Tokyo').
    """
    try:
        # Step A: Convert the location name to coordinates (Geocoding)
        geo_url = f"https://geocoding-api.open-meteo.com/v1/search?name={location}&count=1&language=en&format=json"
        geo_response = requests.get(geo_url).json()
        
        if not geo_response.get("results"):
            return f"Sorry, I couldn't find a location named '{location}'."
            
        loc_data = geo_response["results"][0]
        lat = loc_data["latitude"]
        lon = loc_data["longitude"]
        city_name = loc_data["name"]
        country = loc_data.get("country", "")

        # Step B: Fetch the actual weather using coordinates
        weather_url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current=temperature_2m,relative_humidity_2m,apparent_temperature,wind_speed_10m"
        weather_response = requests.get(weather_url).json()
        
        current = weather_response["current"]
        temp = current["temperature_2m"]
        feels_like = current["apparent_temperature"]
        humidity = current["relative_humidity_2m"]
        wind = current["wind_speed_10m"]

        return (
            f"Current weather for {city_name}, {country}:\n"
            f"- Temperature: {temp}°C (Feels like {feels_like}°C)\n"
            f"- Humidity: {humidity}%\n"
            f"- Wind Speed: {wind} km/h"
        )
        
    except Exception as e:
        return f"An error occurred while fetching the weather data: {str(e)}"

# 3. Setup your tools list
web_search_tool = DuckDuckGoSearchRun()
tools = [web_search_tool, get_current_weather]

# 4. Initialize the model
llm = ChatGroq(model="llama-3.3-70b-versatile")

# 5. Create the Agent by combining the LLM and the tools
agent_executor = create_react_agent(llm, tools)

print("Agent started! Type 'quit' to exit.\n")
print("Try asking me: 'What's the weather like in New York right now?' or 'Should I wear a jacket in Paris?'\n")

# 6. Continuous agent loop
while True:
    user_input = input("You: ")
    
    if user_input.lower() == 'quit':
        print("AI: Goodbye!")
        break
        
    if not user_input.strip():
        continue
        
    response = agent_executor.invoke({"messages": [("user", user_input)]})
    final_reply = response["messages"][-1].content
    print(f"AI: {final_reply}\n")