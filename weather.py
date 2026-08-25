import anthropic
from anthropic import beta_async_tool

client = anthropic.AsyncAnthropic()

# Mock conditions keyed by lowercased city name: (temperature in Celsius, conditions)
WEATHER = {
    "new york": (22, "Partly cloudy"),
    "london": (14, "Light rain"),
    "tokyo": (28, "Humid and overcast"),
    "sydney": (19, "Sunny"),
    "reykjavik": (4, "Windy with snow flurries"),
}

DEFAULT_WEATHER = (18, "Clear")


# Get the current weather for a city.
# Returns mock data for temperature in Celcius and Conditions
def getWeather(city: str) -> tuple[int, str]:
    return WEATHER.get(city.strip().lower(), DEFAULT_WEATHER)


@beta_async_tool
async def getWeatherTool(city: str) -> str:
    """Get the current weather for a city.

    Args:
        city: Name of the city, e.g. "Tokyo".
    """
    temperature, conditions = getWeather(city)
    return f"{city}: {temperature}C, {conditions}"


async def run(userQuestion: str) -> str:
    runner = client.beta.messages.tool_runner(
        model="claude-opus-5",
        max_tokens=16000,
        system="You are a weather assistant. Use the weather tool to answer questions "
               "about current conditions, and report temperatures in Celsius.",
        tools=[getWeatherTool],
        messages=[{"role": "user", "content": userQuestion}],
    )

    # The runner drives the whole tool loop; until_done() returns the final message.
    message = await runner.until_done()
    return "".join(block.text for block in message.content if block.type == "text")


if __name__ == "__main__":
    import asyncio

    print(asyncio.run(run("Is it warmer in Tokyo or London right now?")))
