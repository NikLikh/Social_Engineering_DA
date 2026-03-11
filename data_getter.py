
import pyalex
import pandas as pd
from pyalex import Works

# Cкачиваем статьи
works_list = []

print('Начало скачивания данных')
for page_num in range(1, 51):
    page = Works().search("social engineering").filter(
        publication_year="2023",
    ).paginate(per_page=200, page=page_num)
    
    page = list(page)
    if not page:
        break
    works_list.extend(page)
    if len(works_list) >= 10000:
        works_list = works_list[:10000]
        break
raw_df = pd.DataFrame(works_list)

# Функция для получения имен авторов с проверкой наличия значения
def get_names(data):
    if not data:
        return None
    names = []
    for item in data:
        author = item.get('author', {})
        if author.get('display_name'):
            names.append(author['display_name'])
    if names:
        return ", ".join(names)
    return None

# Функция для получения названий организаций с проверкой наличия значения
def get_places(data):
    if not data:
        return None
    places = []
    for item in data:
        for inst in item.get('institutions', []):
            name = inst.get('display_name')
            if name:
                places.append(name)
    if places:
        return ", ".join(places)
    return None

# Функция для получения названий стран с проверкой наличия значения
def get_lands(data):
    if not data:
        return None
    lands = []
    for item in data:
        for inst in item.get('institutions', []):
            code = inst.get('country_code')
            if code:
                lands.append(code)
    if lands:
        return ", ".join(lands)
    return None

print('Формирование итогового датасета')
# Создаем датафрейм
df = pd.DataFrame({
    'title': raw_df['title'],  
    'doi': raw_df['doi'],  
    'publication_date': raw_df['publication_date'],  
    'language': raw_df['language'],  
    'type': raw_df['type'],  
    'open_access': raw_df['open_access'].apply(lambda x: x.get('is_oa', False) if x else False),
    'authorships': raw_df['authorships'].apply(get_name),
    'authorships_institutions': raw_df['authorships'].apply(get_places),
    'authorships_country': raw_df['authorships'].apply(get_lands),
    'countries_distinct_count': raw_df['countries_distinct_count'],
    'institutions_distinct_count': raw_df['institutions_distinct_count'],
    'cited_by_count': raw_df['cited_by_count'],  
    'referenced_works_count': raw_df['referenced_works_count'],  
    'primary_topic_name': raw_df['primary_topic'].apply(lambda x: x.get('display_name') if x else None),
    'primary_topic_score': raw_df['primary_topic'].apply(lambda x: x.get('score') if x else None),
    'keywords': raw_df['keywords'],
    'biblio_first_page': raw_df['biblio'].apply(lambda x: x.get('first_page') if x else None),
    'biblio_last_page': raw_df['biblio'].apply(lambda x: x.get('last_page') if x else None)
})

# Сохраняем датафрейм в csv
df.to_csv('social_engineering_2023.csv', index=False, encoding='utf-8')
print('Скачивание завершено')