import datetime
import requests
from bs4 import BeautifulSoup
from googlesearch import search
import pyautogui

def get_current_datetime():
    """
    Returns the current date and time as a formatted string.
    """
    now = datetime.datetime.now()
    return f"The current date and time is {now.strftime('%Y-%m-%d %H:%M:%S')}."

def search_web(query):
    """
    Performs a web search and returns the top 3 results.
    """
    try:
        results = list(search(query, num_results=3))
        return f"Here are the top 3 search results for '{query}':\n" + "\n".join(results)
    except Exception as e:
        return f"Sorry, I encountered an error while searching the web: {e}"

def read_webpage(url):
    """
    Reads the text content of a webpage given its URL.
    """
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, 'html.parser')

        for script_or_style in soup(["script", "style"]):
            script_or_style.decompose()

        text = soup.get_text()
        lines = (line.strip() for line in text.splitlines())
        chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
        text = '\n'.join(chunk for chunk in chunks if chunk)

        return f"Content of {url}:\n\n{text[:2000]}"

    except requests.RequestException as e:
        return f"Sorry, I couldn't read the webpage. Error: {e}"

def move_mouse(x, y):
    """
    Moves the mouse to the specified X and Y coordinates.
    """
    try:
        pyautogui.moveTo(int(x), int(y), duration=0.5)
        return f"Mouse moved to ({x}, {y})."
    except Exception as e:
        return f"Error moving mouse: {e}"

def click_mouse():
    """
    Performs a left-click at the current mouse position.
    """
    try:
        pyautogui.click()
        return "Mouse clicked."
    except Exception as e:
        return f"Error clicking mouse: {e}"

def type_text(text):
    """
    Types the given text using the virtual keyboard.
    """
    try:
        pyautogui.write(text, interval=0.05)
        return f"Typed: '{text}'"
    except Exception as e:
        return f"Error typing text: {e}"

def take_screenshot(filename="screenshot.png"):
    """
    Takes a screenshot and saves it to a file.
    """
    try:
        pyautogui.screenshot(filename)
        return f"Screenshot saved as {filename}."
    except Exception as e:
        return f"Error taking screenshot: {e}"

AVAILABLE_TOOLS = {
    "get_current_datetime": get_current_datetime,
    "search_web": search_web,
    "read_webpage": read_webpage,
    "move_mouse": move_mouse,
    "click_mouse": click_mouse,
    "type_text": type_text,
    "take_screenshot": take_screenshot,
}
