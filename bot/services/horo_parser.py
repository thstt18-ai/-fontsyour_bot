import aiohttp, bs4, datetime, asyncio
from typing import Optional

CACHE = {}   # {sign: (date, text)}

async def get_horoscope(sign: str) -> Optional[str]:
    today = datetime.date.today()
    cached_date, cached_text = CACHE.get(sign, (None, None))
    if cached_date == today:
        return cached_text

    url = f'https://www.astrostar.ru/horoscope/day/{sign}/'   # пример источника
    try:
        async with aiohttp.ClientSession() as sess:
            async with sess.get(url) as resp:
                if resp.status != 200:
                    return 'Гороскоп временно недоступен'
                soup = bs4.BeautifulSoup(await resp.text(), 'lxml')
                text = soup.select_one('.horoText').get_text(strip=True)
                CACHE[sign] = (today, text)
                return text
    except Exception:
        return 'Гороскоп временно недоступен'