import asyncio
import aiohttp
from bs4 import BeautifulSoup
import json


async def is_button_next(session, url):
    try:
        async with session.get(url) as response:
            html = await response.text()
            soup = BeautifulSoup(html, 'html.parser')
            if soup.find("li", class_="next"):
                return True
            return False
    except Exception as ex:
        raise Exception(f"Exception is: {ex}")


async def counter_page(session, url):
    number_of_page = 1
    button_checker = True
    while button_checker:
        button_checker = await is_button_next(session, url)
        if button_checker:
            url = url.replace(f"/{number_of_page}/", f"/{number_of_page + 1}/")
            number_of_page += 1
        else:
            break
    return number_of_page


async def scrape_page(semaphore, session, url):
    async with semaphore:
        try:
            async with session.get(url, timeout=10) as response:
                response.raise_for_status()

                html = await response.text()
                soup = BeautifulSoup(html, "html.parser")

                quotes_on_page = []
                for item in soup.find_all("div", class_="quote"):
                    quotes_on_page.append({
                        "author": item.find("small", class_="author").text,
                        "text": item.find("span", class_="text").text
                    })
                print(f"{url} was scraped")
                return quotes_on_page
        except (aiohttp.ClientError, asyncio.TimeoutError) as e:
            print(f"Error scraping {url}: {e}")
            return []


async def write_to_json(data):
    with open("quotes.json", "w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=4)



async def main():
    home_url = "https://quotes.toscrape.com/page/1/"
    url = "https://quotes.toscrape.com/"
    all_data = []
    async with aiohttp.ClientSession() as session:
        numbers_of_page = await counter_page(session, home_url)
        sm = asyncio.Semaphore(10)
        try:
            tasks = [scrape_page(sm, session, url + f"page/{number_of_page}/") for number_of_page in range(1, numbers_of_page + 1)]
            result_of_parsing = await asyncio.gather(*tasks)
        except Exception as ex:
            print(f"Exception is {ex}")

        all_data = [data for array in result_of_parsing for data in array]

        await write_to_json(all_data)

asyncio.run(main())