"""All tools the agent can call.

Each tool is a LangChain structured tool (typed arguments + docstring), so the
LLM receives a proper JSON schema and does native tool calling.

Tools that need an API key or URL are built by `build_tools(keys)` as closures
over the keys the user entered on the setup screen — nothing is read from
global state.
"""
from __future__ import annotations

import ast
import math
import operator
import re
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from datetime import datetime
from typing import Callable, Dict, List, Optional

import requests
from langchain_core.tools import BaseTool, tool

try:
    from zoneinfo import ZoneInfo
except ImportError:  # pragma: no cover
    ZoneInfo = None  # type: ignore

HTTP_TIMEOUT = 12
UA = {"User-Agent": "AgenticChatbot/1.0 (educational project)"}


def _get(url: str, **kwargs) -> requests.Response:
    headers = {**UA, **kwargs.pop("headers", {})}
    resp = requests.get(url, headers=headers, timeout=HTTP_TIMEOUT, **kwargs)
    resp.raise_for_status()
    return resp


# ───────────────────────────── Knowledge & search ─────────────────────────────

@tool
def wikipedia_search(query: str) -> str:
    """Look up a topic on Wikipedia and return a short summary of the best match.
    Use for facts about people, places, history, science and general knowledge."""
    try:
        search = _get(
            "https://en.wikipedia.org/w/api.php",
            params={"action": "query", "list": "search", "srsearch": query,
                    "format": "json", "srlimit": 1},
        ).json()
        hits = search.get("query", {}).get("search", [])
        if not hits:
            return f"No Wikipedia article found for '{query}'."
        title = hits[0]["title"]
        summary = _get(
            "https://en.wikipedia.org/api/rest_v1/page/summary/"
            + requests.utils.quote(title.replace(" ", "_"))
        ).json()
        return (f"**{summary.get('title', title)}**\n{summary.get('extract', '')}\n"
                f"Source: {summary.get('content_urls', {}).get('desktop', {}).get('page', '')}")
    except Exception as e:
        return f"Wikipedia error: {e}"


@tool
def arxiv_search(query: str, max_results: int = 3) -> str:
    """Search arXiv for research papers. Returns title, authors, date, link and abstract snippet."""
    try:
        resp = _get(
            "https://export.arxiv.org/api/query",
            params={"search_query": f"all:{query}", "start": 0,
                    "max_results": max(1, min(max_results, 5))},
        )
        ns = {"a": "http://www.w3.org/2005/Atom"}
        root = ET.fromstring(resp.text)
        entries = root.findall("a:entry", ns)
        if not entries:
            return f"No arXiv papers found for '{query}'."
        out = []
        for e in entries:
            title = " ".join(e.findtext("a:title", "", ns).split())
            authors = ", ".join(a.findtext("a:name", "", ns) for a in e.findall("a:author", ns)[:4])
            date = e.findtext("a:published", "", ns)[:10]
            link = e.findtext("a:id", "", ns)
            abstract = " ".join(e.findtext("a:summary", "", ns).split())[:350]
            out.append(f"- **{title}** ({date})\n  {authors}\n  {link}\n  {abstract}…")
        return "\n".join(out)
    except Exception as e:
        return f"arXiv error: {e}"


@tool
def dictionary_lookup(word: str) -> str:
    """Get definitions, part of speech and an example sentence for an English word."""
    try:
        resp = requests.get(
            f"https://api.dictionaryapi.dev/api/v2/entries/en/{requests.utils.quote(word)}",
            headers=UA, timeout=HTTP_TIMEOUT,
        )
        if resp.status_code == 404:
            return f"No definition found for '{word}'."
        resp.raise_for_status()
        entry = resp.json()[0]
        lines = [f"**{entry.get('word', word)}** {entry.get('phonetic', '')}".strip()]
        for meaning in entry.get("meanings", [])[:3]:
            d = meaning["definitions"][0]
            line = f"- *{meaning['partOfSpeech']}*: {d['definition']}"
            if d.get("example"):
                line += f' — e.g. "{d["example"]}"'
            lines.append(line)
        return "\n".join(lines)
    except Exception as e:
        return f"Dictionary error: {e}"


@tool
def read_webpage(url: str) -> str:
    """Fetch a public web page (http/https) and return its readable text (first ~3000 chars).
    Use when the user gives a link or a search result needs to be read in full."""
    if not re.match(r"^https?://", url):
        return "Please provide a full http(s) URL."
    try:
        html = _get(url).text
        html = re.sub(r"(?is)<(script|style|noscript|svg|head).*?</\1>", " ", html)
        text = re.sub(r"(?s)<[^>]+>", " ", html)
        text = re.sub(r"&nbsp;|&#160;", " ", text)
        text = re.sub(r"\s+", " ", text).strip()
        return text[:3000] or "The page had no readable text."
    except Exception as e:
        return f"Could not read page: {e}"


# ───────────────────────────────── Weather ────────────────────────────────────

WMO_CODES = {
    0: "clear sky", 1: "mainly clear", 2: "partly cloudy", 3: "overcast", 45: "fog",
    48: "rime fog", 51: "light drizzle", 53: "drizzle", 55: "dense drizzle",
    61: "light rain", 63: "rain", 65: "heavy rain", 71: "light snow", 73: "snow",
    75: "heavy snow", 80: "rain showers", 81: "heavy showers", 82: "violent showers",
    95: "thunderstorm", 96: "thunderstorm with hail", 99: "severe thunderstorm",
}


def _geocode(city: str) -> Optional[dict]:
    data = _get("https://geocoding-api.open-meteo.com/v1/search",
                params={"name": city, "count": 1}).json()
    results = data.get("results") or []
    return results[0] if results else None


@tool
def weather_forecast(city: str, days: int = 3) -> str:
    """Get a daily weather forecast (up to 7 days) for a city: min/max temperature,
    conditions and rain chance."""
    try:
        place = _geocode(city)
        if not place:
            return f"Could not find a city called '{city}'."
        days = max(1, min(days, 7))
        data = _get("https://api.open-meteo.com/v1/forecast", params={
            "latitude": place["latitude"], "longitude": place["longitude"],
            "daily": "temperature_2m_max,temperature_2m_min,weathercode,precipitation_probability_max",
            "timezone": "auto", "forecast_days": days,
        }).json()["daily"]
        lines = [f"Forecast for {place['name']}, {place.get('country', '')}:"]
        for i, day in enumerate(data["time"]):
            lines.append(
                f"- {day}: {WMO_CODES.get(data['weathercode'][i], 'mixed')}, "
                f"{data['temperature_2m_min'][i]}–{data['temperature_2m_max'][i]}°C, "
                f"rain chance {data['precipitation_probability_max'][i]}%"
            )
        return "\n".join(lines)
    except Exception as e:
        return f"Forecast error: {e}"


@tool
def air_quality(city: str) -> str:
    """Get the current air quality for a city: US AQI, PM2.5, PM10 and a health hint."""
    try:
        place = _geocode(city)
        if not place:
            return f"Could not find a city called '{city}'."
        cur = _get("https://air-quality-api.open-meteo.com/v1/air-quality", params={
            "latitude": place["latitude"], "longitude": place["longitude"],
            "current": "us_aqi,pm2_5,pm10",
        }).json()["current"]
        aqi = cur.get("us_aqi") or 0
        level = ("Good" if aqi <= 50 else "Moderate" if aqi <= 100 else "Unhealthy for sensitive groups"
                 if aqi <= 150 else "Unhealthy" if aqi <= 200 else "Very unhealthy" if aqi <= 300 else "Hazardous")
        return (f"Air quality in {place['name']}, {place.get('country', '')}: US AQI {aqi} ({level}), "
                f"PM2.5 {cur.get('pm2_5')} µg/m³, PM10 {cur.get('pm10')} µg/m³.")
    except Exception as e:
        return f"Air quality error: {e}"


def make_current_weather_tool(openweather_key: str) -> BaseTool:
    """Current weather. Uses OpenWeatherMap when a key is set, otherwise the keyless Open-Meteo API."""

    @tool
    def get_current_weather(city: str) -> str:
        """Get the current weather for a city: temperature, feels-like, humidity, wind and conditions."""
        try:
            if openweather_key:
                d = _get("https://api.openweathermap.org/data/2.5/weather",
                         params={"q": city, "units": "metric", "appid": openweather_key}).json()
                return (f"Weather in {d['name']}, {d['sys'].get('country', '')}: "
                        f"{d['weather'][0]['description']}, {d['main']['temp']}°C "
                        f"(feels like {d['main']['feels_like']}°C), humidity {d['main']['humidity']}%, "
                        f"wind {d['wind']['speed']} m/s. [source: OpenWeatherMap]")
            place = _geocode(city)
            if not place:
                return f"Could not find a city called '{city}'."
            cur = _get("https://api.open-meteo.com/v1/forecast", params={
                "latitude": place["latitude"], "longitude": place["longitude"],
                "current": "temperature_2m,apparent_temperature,relative_humidity_2m,wind_speed_10m,weathercode",
            }).json()["current"]
            return (f"Weather in {place['name']}, {place.get('country', '')}: "
                    f"{WMO_CODES.get(cur['weathercode'], 'mixed')}, {cur['temperature_2m']}°C "
                    f"(feels like {cur['apparent_temperature']}°C), humidity {cur['relative_humidity_2m']}%, "
                    f"wind {cur['wind_speed_10m']} km/h. [source: Open-Meteo]")
        except Exception as e:
            return f"Weather error: {e}"

    return get_current_weather


# ───────────────────────────────── Finance ────────────────────────────────────

@tool
def currency_convert(amount: float, from_currency: str, to_currency: str) -> str:
    """Convert money between currencies using live ECB exchange rates.
    Use ISO codes like USD, INR, EUR, GBP, JPY."""
    try:
        f, t = from_currency.upper().strip(), to_currency.upper().strip()
        if f == t:
            return f"{amount:,.2f} {f} = {amount:,.2f} {t}"
        data = _get("https://api.frankfurter.app/latest",
                    params={"amount": amount, "from": f, "to": t}).json()
        value = data["rates"][t]
        return f"{amount:,.2f} {f} = {value:,.2f} {t} (rate date {data['date']})"
    except Exception as e:
        return f"Currency conversion error: {e}"


@tool
def crypto_price(coin: str, vs_currency: str = "usd") -> str:
    """Get the live price and 24h change of a cryptocurrency (e.g. bitcoin, ethereum, solana)."""
    try:
        coin_id = coin.lower().strip()
        aliases = {"btc": "bitcoin", "eth": "ethereum", "sol": "solana", "doge": "dogecoin",
                   "xrp": "ripple", "ada": "cardano", "bnb": "binancecoin"}
        coin_id = aliases.get(coin_id, coin_id)
        vs = vs_currency.lower()
        data = _get("https://api.coingecko.com/api/v3/simple/price", params={
            "ids": coin_id, "vs_currencies": vs, "include_24hr_change": "true"}).json()
        if coin_id not in data:
            return f"Unknown coin '{coin}'. Try its full name, e.g. 'bitcoin'."
        price = data[coin_id][vs]
        change = data[coin_id].get(f"{vs}_24h_change") or 0
        return f"{coin_id.title()}: {price:,.2f} {vs.upper()} ({change:+.2f}% in 24h)"
    except Exception as e:
        return f"Crypto price error: {e}"


@tool
def emi_calculator(principal: float, annual_interest_rate: float, tenure_months: int) -> str:
    """Calculate the monthly EMI, total interest and total payment for a loan.
    annual_interest_rate is a percentage, e.g. 9.5 for 9.5%."""
    if principal <= 0 or tenure_months <= 0:
        return "Principal and tenure must be positive."
    r = annual_interest_rate / 12 / 100
    emi = principal / tenure_months if r == 0 else principal * r * (1 + r) ** tenure_months / ((1 + r) ** tenure_months - 1)
    total = emi * tenure_months
    return (f"Loan ₹{principal:,.0f} at {annual_interest_rate}% for {tenure_months} months:\n"
            f"- Monthly EMI: ₹{emi:,.2f}\n- Total interest: ₹{total - principal:,.2f}\n"
            f"- Total payment: ₹{total:,.2f}")


def make_loan_tool(loan_api_url: str) -> BaseTool:
    base = loan_api_url.rstrip("/")

    @tool
    def get_customer_loan(customer_name: str) -> str:
        """Fetch a customer's loan record (amount, interest rate, duration) from the
        company loan database by the customer's first name."""
        try:
            resp = requests.get(f"{base}/loans/{requests.utils.quote(customer_name.strip())}",
                                timeout=HTTP_TIMEOUT)
            if resp.status_code == 404:
                return f"No loan record found for '{customer_name}'."
            resp.raise_for_status()
            d = resp.json()
            return (f"Loan details for {d.get('customerName', customer_name)}:\n"
                    f"- Amount: ₹{d.get('loanAmount'):,}\n- Interest rate: {d.get('interestRate')}%\n"
                    f"- Duration: {d.get('durationMonths')} months")
        except requests.ConnectionError:
            return f"Loan API is not reachable at {base}. Is `python loan.py` running?"
        except Exception as e:
            return f"Loan API error: {e}"

    return get_customer_loan


# ──────────────────────────────── Utilities ───────────────────────────────────

_OPS = {
    ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
    ast.Div: operator.truediv, ast.FloorDiv: operator.floordiv, ast.Mod: operator.mod,
    ast.Pow: operator.pow, ast.USub: operator.neg, ast.UAdd: operator.pos,
}
_FUNCS = {name: getattr(math, name) for name in (
    "sqrt", "sin", "cos", "tan", "log", "log10", "log2", "exp", "floor", "ceil",
    "factorial", "radians", "degrees", "asin", "acos", "atan")}
_FUNCS.update({"abs": abs, "round": round, "min": min, "max": max})
_CONSTS = {"pi": math.pi, "e": math.e, "tau": math.tau}


def _safe_eval(node):
    if isinstance(node, ast.Expression):
        return _safe_eval(node.body)
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return node.value
    if isinstance(node, ast.Name) and node.id in _CONSTS:
        return _CONSTS[node.id]
    if isinstance(node, ast.BinOp) and type(node.op) in _OPS:
        left, right = _safe_eval(node.left), _safe_eval(node.right)
        if isinstance(node.op, ast.Pow) and abs(right) > 1000:
            raise ValueError("exponent too large")
        return _OPS[type(node.op)](left, right)
    if isinstance(node, ast.UnaryOp) and type(node.op) in _OPS:
        return _OPS[type(node.op)](_safe_eval(node.operand))
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in _FUNCS:
        return _FUNCS[node.func.id](*[_safe_eval(a) for a in node.args])
    raise ValueError("unsupported expression")


@tool
def calculator(expression: str) -> str:
    """Evaluate a math expression exactly. Supports + - * / // % **, parentheses,
    sqrt, sin, cos, tan, log, log10, exp, factorial, abs, round, pi, e.
    Always use this instead of doing arithmetic in your head."""
    try:
        expr = expression.replace("^", "**").replace("×", "*").replace("÷", "/")
        result = _safe_eval(ast.parse(expr, mode="eval"))
        if isinstance(result, float) and result.is_integer():
            result = int(result)
        return f"{expression} = {result}"
    except Exception as e:
        return f"Could not evaluate '{expression}': {e}"


@tool
def current_datetime(timezone: str = "Asia/Kolkata") -> str:
    """Get the current date, time and weekday in an IANA timezone
    (e.g. Asia/Kolkata, America/New_York, Europe/London, UTC)."""
    try:
        now = datetime.now(ZoneInfo(timezone)) if ZoneInfo else datetime.utcnow()
        return now.strftime(f"%A, %d %B %Y, %I:%M %p ({timezone})")
    except Exception:
        return f"Unknown timezone '{timezone}'. Use an IANA name like 'Asia/Kolkata'."


_UNITS: Dict[str, Dict[str, float]] = {
    "length": {"mm": 0.001, "cm": 0.01, "m": 1, "km": 1000, "in": 0.0254, "ft": 0.3048,
               "yd": 0.9144, "mi": 1609.344},
    "mass": {"mg": 1e-6, "g": 0.001, "kg": 1, "t": 1000, "oz": 0.0283495, "lb": 0.453592},
    "volume": {"ml": 0.001, "l": 1, "gal": 3.78541, "cup": 0.24, "floz": 0.0295735},
    "speed": {"m/s": 1, "km/h": 1 / 3.6, "mph": 0.44704, "knot": 0.514444},
    "data": {"b": 1, "kb": 1e3, "mb": 1e6, "gb": 1e9, "tb": 1e12},
}


@tool
def unit_converter(value: float, from_unit: str, to_unit: str) -> str:
    """Convert between units of length (mm cm m km in ft yd mi), mass (mg g kg t oz lb),
    volume (ml l gal cup floz), speed (m/s km/h mph knot), data (b kb mb gb tb)
    and temperature (c f k)."""
    f, t = from_unit.lower().strip(), to_unit.lower().strip()
    temps = {"c", "f", "k", "celsius", "fahrenheit", "kelvin"}
    if f in temps and t in temps:
        f, t = f[0], t[0]
        c = value if f == "c" else (value - 32) * 5 / 9 if f == "f" else value - 273.15
        out = c if t == "c" else c * 9 / 5 + 32 if t == "f" else c + 273.15
        return f"{value} °{f.upper()} = {out:.2f} °{t.upper()}"
    for group in _UNITS.values():
        if f in group and t in group:
            return f"{value} {f} = {value * group[f] / group[t]:,.4g} {t}"
    return f"Cannot convert '{from_unit}' to '{to_unit}'."


@tool
def public_holidays(country_code: str, year: Optional[int] = None) -> str:
    """List public holidays for a country (2-letter ISO code like US, GB, DE, FR, JP) in a given year."""
    try:
        year = year or datetime.now().year
        resp = _get(f"https://date.nager.at/api/v3/PublicHolidays/{year}/{country_code.upper()}")
        if resp.status_code == 204 or not resp.content:
            return (f"The holiday data source has no data for '{country_code.upper()}'. "
                    "Try web_search or answer from general knowledge, and say so.")
        data = resp.json()
        return f"Public holidays in {country_code.upper()} {year}:\n" + "\n".join(
            f"- {h['date']}: {h['localName']} ({h['name']})" for h in data)
    except Exception as e:
        return f"Holiday lookup error: {e} (country may not be supported)"


def make_web_search_tool(tavily_key: str) -> BaseTool:
    @tool
    def web_search(query: str) -> str:
        """Search the live web for recent news, current events, prices or anything
        not in your training data. Returns top results with snippets and URLs."""
        try:
            resp = requests.post(
                "https://api.tavily.com/search",
                headers={"Authorization": f"Bearer {tavily_key}"},
                json={"api_key": tavily_key, "query": query, "max_results": 5,
                      "include_answer": True},
                timeout=20,
            )
            resp.raise_for_status()
            data = resp.json()
            parts = []
            if data.get("answer"):
                parts.append(f"Summary: {data['answer']}")
            for r in data.get("results", []):
                parts.append(f"- {r['title']} ({r['url']})\n  {r.get('content', '')[:300]}")
            return "\n".join(parts) or "No results."
        except Exception as e:
            return f"Web search error: {e}"

    return web_search


# ─────────────────────────────── Tool registry ────────────────────────────────

@dataclass
class ToolSpec:
    key: str            # stable id (= tool name)
    label: str
    icon: str
    category: str
    requires: Optional[str]  # name of the key/URL it needs, or None
    factory: Callable[[dict], BaseTool]


TOOL_SPECS: List[ToolSpec] = [
    ToolSpec("web_search", "Web search", "🔎", "Knowledge", "tavily",
             lambda k: make_web_search_tool(k["tavily"])),
    ToolSpec("wikipedia_search", "Wikipedia", "📚", "Knowledge", None, lambda k: wikipedia_search),
    ToolSpec("arxiv_search", "arXiv papers", "📄", "Knowledge", None, lambda k: arxiv_search),
    ToolSpec("dictionary_lookup", "Dictionary", "📖", "Knowledge", None, lambda k: dictionary_lookup),
    ToolSpec("read_webpage", "Read web page", "🔗", "Knowledge", None, lambda k: read_webpage),
    ToolSpec("get_current_weather", "Current weather", "🌤️", "Weather", None,
             lambda k: make_current_weather_tool(k.get("openweather", ""))),
    ToolSpec("weather_forecast", "Forecast", "📅", "Weather", None, lambda k: weather_forecast),
    ToolSpec("air_quality", "Air quality", "🌫️", "Weather", None, lambda k: air_quality),
    ToolSpec("get_customer_loan", "Customer loan", "🏦", "Finance", "loan_api_url",
             lambda k: make_loan_tool(k["loan_api_url"])),
    ToolSpec("emi_calculator", "EMI calculator", "🧾", "Finance", None, lambda k: emi_calculator),
    ToolSpec("currency_convert", "Currency", "💱", "Finance", None, lambda k: currency_convert),
    ToolSpec("crypto_price", "Crypto price", "🪙", "Finance", None, lambda k: crypto_price),
    ToolSpec("calculator", "Calculator", "🧮", "Utilities", None, lambda k: calculator),
    ToolSpec("current_datetime", "Date & time", "🕒", "Utilities", None, lambda k: current_datetime),
    ToolSpec("unit_converter", "Unit converter", "📏", "Utilities", None, lambda k: unit_converter),
    ToolSpec("public_holidays", "Holidays", "🎉", "Utilities", None, lambda k: public_holidays),
]

SPEC_BY_KEY = {s.key: s for s in TOOL_SPECS}


def tool_available(spec: ToolSpec, keys: dict) -> bool:
    return spec.requires is None or bool(keys.get(spec.requires))


def build_tools(keys: dict, enabled: Optional[set] = None) -> List[BaseTool]:
    """Instantiate every tool whose key is present and that the user has enabled."""
    tools = []
    for spec in TOOL_SPECS:
        if not tool_available(spec, keys):
            continue
        if enabled is not None and spec.key not in enabled:
            continue
        tools.append(spec.factory(keys))
    return tools
