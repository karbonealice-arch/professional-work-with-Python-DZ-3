import requests
from bs4 import BeautifulSoup
from datetime import datetime, timezone, timedelta

KEYWORDS = ['дизайн', 'фото', 'web', 'python']
URL = 'https://habr.com/ru/articles/'
HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
}

def get_article_text(link):
    try:
        response = requests.get(link, headers=HEADERS, timeout=10)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, 'html.parser')
        article_body = soup.find('div', class_='tm-article-body')
        if article_body:
            return article_body.get_text(strip=True).lower()
        return ''
    except Exception as e:
        print(f"Ошибка при загрузке статьи {link}: {e}")
        return ''

def find_matches():
    try:
        response = requests.get(URL, headers=HEADERS)
        response.raise_for_status()
    except requests.RequestException as e:
        print(f"Ошибка при загрузке страницы {URL}: {e}")
        return

    soup = BeautifulSoup(response.text, 'html.parser')
    articles = soup.find_all('article', class_='tm-articles-list__item')
    moscow_tz = timezone(timedelta(hours=3))

    flag_matches_found = False

    for article in articles:
        time_tag = article.find('time')
        if not time_tag or not time_tag.get('title'):
            continue
        try:
            date_str = article.find('time')['title']
            utc_dt = datetime.strptime(date_str, '%Y-%m-%d, %H:%M')
            utc_dt = utc_dt.replace(tzinfo=timezone.utc)
            moscow_dt = utc_dt.astimezone(moscow_tz)
            date = moscow_dt.strftime('%d.%m.%Y, %H:%M (мск.)')
        except (ValueError, KeyError):
            continue

        heading_tag = article.find('a', class_='tm-title__link')
        if not heading_tag:
            continue
        title_span = heading_tag.find('span')
        if not title_span:
            continue
        title = title_span.get_text(strip=True)
        if not title:
            continue

        href = heading_tag.get('href')
        if not href:
            continue
        link = 'https://habr.com' + href

        preview_text = ''
        preview_div = article.find('div', class_='tm-article-body tm-article-snippet__lead')
        if preview_div:
            preview_text = preview_div.get_text(strip=True)

        combined_text = (title + ' ' + preview_text).lower()

        if any(keyword.lower() in combined_text for keyword in KEYWORDS):
            print(f'<{date}> - <{title}> - <{link}>')
            flag_matches_found = True
            continue

        full_text = get_article_text(link)
        if any(keyword.lower() in full_text for keyword in KEYWORDS):
            print(f'<{date}> - <{title}> - <{link}>')
            flag_matches_found = True

    if not flag_matches_found:
        print("Совпадений по ключевым словам не найдено.")

if __name__ == '__main__':
    find_matches()