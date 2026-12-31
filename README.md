# Weather App with Live OpenWeather API — Project 05

A Python desktop weather application that gets live city weather and a five-day forecast from the OpenWeather API. It displays temperature in Celsius, feels-like temperature, humidity, wind speed and a short forecast. A command-line version is also included.

## Features
- Live current weather using the OpenWeather Current Weather API.
- Five-day forecast; displays one reading per date, choosing the reading closest to midday.
- Tkinter graphical interface and optional command-line interface.
- City-not-found, invalid API key, network and request-limit error handling.
- API key stored in `.env`, not hard-coded in Python.
- Ten-minute in-memory cache to reduce repeated API calls.

## Requirements
- Python 3.9 or newer
- Internet connection
- Free OpenWeather account and API key

## Setup in VS Code

1. Download or clone this repository and open the project folder in VS Code.
2. Open the VS Code terminal: **Terminal → New Terminal**.
3. Create a virtual environment:

   **Windows**
   ```bash
   py -m venv .venv
   .venv\\Scripts\\activate
   ```

   **macOS/Linux**
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

4. Install the libraries:
   ```bash
   pip install -r requirements.txt
   ```
5. Create a file named `.env` in the same folder as `main.py`. Copy the line below into it and replace the sample value with your own API key:
   ```text
   OPENWEATHER_KEY=your_actual_api_key
   ```
6. Save the file. Do not share your key or upload `.env` to GitHub. The `.gitignore` file already excludes it.
7. Run the graphical app:
   ```bash
   python main.py
   ```

   To run the command-line version:
   ```bash
   python main.py --cli
   ```

## Getting an OpenWeather API key

1. Create an account at https://openweathermap.org/.
2. Open your API keys section and copy your key.
3. Put the key in `.env` as shown above.
4. A newly created key may take some time to become active. If you receive HTTP 401, check the key and wait before trying again.

## Test the application

Try at least five cities, for example:
- Chennai
- Karur
- Coimbatore
- Bengaluru
- Mumbai

Also test an intentionally misspelled city name to check the 404 error handling. Your results depend on live weather and API availability.

## Project structure

```text
Weather_App_Project_05/
├── main.py
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## API key security

The API key is read from an environment file using `python-dotenv`. It is not written inside `main.py`. The `.env` file is ignored by Git, and only `.env.example` with a placeholder is included in the repository. Never paste your real key into screenshots, README files, public messages or GitHub. If a key is exposed, revoke it in your OpenWeather account and generate a new one.

## What to submit to InternCircle

1. Public GitHub repository link containing `main.py`, `requirements.txt`, `.env.example`, `.gitignore` and this README.
2. A screenshot of the running application showing a real weather result and forecast.
3. A short note explaining API-key protection (you can adapt the security section above).

Make sure the repository is public or otherwise accessible to the mentor. Do not upload `.env`.

## Troubleshooting

- **`ModuleNotFoundError`**: Activate `.venv`, then run `pip install -r requirements.txt`.
- **HTTP 401**: Check the API key; newly created keys may need time to activate.
- **City not found**: Check spelling and try a well-known city.
- **Network error**: Check your internet connection.
- **Tkinter not available on Linux**: Install the OS package for Python Tkinter, then run again.
