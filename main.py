from fake_headers import Headers
import requests
import bs4
from tqdm import tqdm
from datetime import datetime


def habr_latest_news():
    headers = Headers(browser='chrome', os='win').generate()
    url = "https://habr.com/ru/articles/"
    response = requests.get(url, headers=headers)
    soup = bs4.BeautifulSoup(response.text, features='lxml')
    articles_block = soup.select_one('div.tm-articles-list')
    articles_list = articles_block.select('div.article-snippet')
    parsed_data = []
    for article in tqdm(articles_list, desc=f'Получаем список последних {len(articles_list)}'
                                            f' новостей с сайта Habr.ru'):
        link = 'https://habr.com' + article.select_one('a.tm-title__link')['href']
        preview_text = article.select_one('div.article-formatted-body').text.strip()
        response_art = requests.get(link, headers=headers)
        article_soup = bs4.BeautifulSoup(response_art.text, features='lxml')
        title = article_soup.select_one('h1').text.strip()
        time = article.select_one('time')['datetime']
        text = article_soup.select_one('div.article-body').text.strip()

        parsed_data.append({
            'title': title,
            'link': link,
            'time': time,
            'text': text,
            'preview_text': preview_text,
        })
    return parsed_data

def words_search_news(news, words):
    print()
    for article in tqdm(news, desc=f'Ищем новости, в которых встречаются ли '
                                   f'ключевые слова - {words} в заголовке, '
                                   f'тексте-превью, или в основном тексте.'):
        for word in words:
            if (word.lower() in article['text'].lower()
                    or word.lower() in article['preview_text'].lower()
                    or word.lower() in article['title'].lower()):
                print(f'{datetime.fromisoformat(article['time'].replace('Z', '+00:00')).strftime("%d.%m.%Y %H:%M")} '
                      f'- {article['title']} - {article['link']}')
            break

if __name__ == '__main__':
    data = habr_latest_news()
    keywords = ['дизайн', 'фото', 'web', 'python']
    words_search_news(data, keywords)