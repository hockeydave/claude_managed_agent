import anthropic

client = anthropic.Anthropic()

# Give Claude this prompt to get it to generate the code for the 2 funcation stubs below.
# Implement the two functions in @src/weather.py

# Get the current weather for a city.  
# Returns mock data for temperature in Celcius and Conditions
def getWeather(city: str)-> tuple[int, str]:
    # TODO: implement with hardcoded responses for five cities and a sensible default
    return

async def run(userQuestion: str)->str:
    # TODO: build a tool runner that exposes getWeahter and answers userQuestion
    return