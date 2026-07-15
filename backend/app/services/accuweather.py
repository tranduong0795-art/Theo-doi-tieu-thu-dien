import os
import subprocess
import tempfile
import re
from typing import Optional, Dict, Any, List
from bs4 import BeautifulSoup

# Global cache for resolved location URLs
LOCATION_URL_CACHE: Dict[str, str] = {}

def get_obscura_path() -> str:
    # Look for obscura.exe in backend/bin
    base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    obscura_path = os.path.join(base_dir, "bin", "obscura.exe")
    if not os.path.exists(obscura_path):
        # Fallback for linux/mac if used
        obscura_path = os.path.join(base_dir, "bin", "obscura")
    return obscura_path


def run_obscura_fetch(url: str) -> Optional[str]:
    """Run obscura CLI to fetch and return the HTML content."""
    obscura_path = get_obscura_path()
    if not os.path.exists(obscura_path):
        print(f"[AccuWeather] Error: obscura binary not found at {obscura_path}")
        return None

    # Use a temporary file to dump HTML to avoid stdout encoding issues
    with tempfile.NamedTemporaryFile(delete=False, suffix=".html") as tmp:
        tmp_path = tmp.name

    try:
        # Build command: obscura fetch <url> --stealth --dump html
        cmd = [
            obscura_path, "fetch", url, "--stealth", "--dump", "html"
        ]
        
        # We use Popen and redirect stdout to our temp file
        with open(tmp_path, "wb") as f_out:
            process = subprocess.Popen(cmd, stdout=f_out, stderr=subprocess.PIPE)
            _, stderr_data = process.communicate(timeout=60)
            
        if process.returncode != 0:
            print(f"[AccuWeather] Obscura failed for {url}")
            return None
            
        # Read the dumped HTML
        with open(tmp_path, "rb") as f_in:
            raw_data = f_in.read()
            try:
                html = raw_data.decode("utf-8")
            except UnicodeDecodeError:
                html = raw_data.decode("utf-16", errors="ignore")
                
        return html
    except Exception as e:
        print(f"[AccuWeather] Error running obscura: {e}")
        return None
    finally:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)


def resolve_location_url_path(province: str) -> Optional[str]:
    """
    Search for province and extract the /cityname/locationkey/ part.
    Returns something like "haiphong/353511"
    """
    search_query = province.replace("TP. ", "").replace("Tỉnh ", "").strip()
    if search_query in LOCATION_URL_CACHE:
        return LOCATION_URL_CACHE[search_query]

    search_url = f"https://www.accuweather.com/vi/search-locations?query={search_query}"
    html = run_obscura_fetch(search_url)
    if not html:
        return None

    soup = BeautifulSoup(html, "html.parser")
    
    # Method 1: Check canonical link if it auto-redirected
    canonical = soup.find("link", rel="canonical")
    if canonical and canonical.get("href"):
        href = canonical["href"]
        match = re.search(r"\/vn\/([^\/]+\/\d+)\/", href)
        if match:
            path = match.group(1)
            LOCATION_URL_CACHE[search_query] = path
            return path
            
    # Method 2: Look at search results list
    links = soup.select(".locations-list a")
    if links:
        href = links[0].get("href", "")
        match = re.search(r"\/vn\/([^\/]+\/\d+)\/", href)
        if match:
            path = match.group(1)
            LOCATION_URL_CACHE[search_query] = path
            return path

    return None


def parse_temperature(temp_str: str) -> float:
    """Parse string like '33°' to float 33.0"""
    clean_str = temp_str.replace("°", "").strip()
    try:
        return float(clean_str)
    except ValueError:
        return 0.0


def get_monthly_historical_weather(province: str, year: int, month: int) -> List[Dict[str, Any]]:
    """
    Scrape AccuWeather monthly page for the given province, year, and month.
    Returns a list of daily temperature dictionaries.
    """
    url_path = resolve_location_url_path(province)
    if not url_path:
        print(f"[AccuWeather] Could not resolve location for {province}")
        return []

    loc_key = url_path.split("/")[-1]
    monthly_url = f"https://www.accuweather.com/vi/vn/{url_path}/month/{loc_key}?monyr={month}/1/{year}"
    
    html = run_obscura_fetch(monthly_url)
    if not html:
        return []

    soup = BeautifulSoup(html, "html.parser")
    day_panels = soup.select(".monthly-daypanel")
    
    results = []
    for panel in day_panels:
        date_el = panel.select_one(".date")
        if not date_el:
            continue
            
        day_str = date_el.text.strip()
        try:
            day_num = int(day_str)
        except ValueError:
            continue
            
        high_el = panel.select_one(".high")
        low_el = panel.select_one(".low")
        
        if high_el and low_el:
            max_temp = parse_temperature(high_el.text)
            min_temp = parse_temperature(low_el.text)
            avg_temp = round((max_temp + min_temp) / 2.0, 1)
            
            results.append({
                "day": day_num,
                "max_temp": max_temp,
                "min_temp": min_temp,
                "avg_temp": avg_temp,
            })
            
    # Filter only the current month's days.
    filtered = []
    started = False
    for r in results:
        if r["day"] == 1:
            if not started:
                started = True
            else:
                break
        
        if started:
            filtered.append(r)
            
    return filtered
