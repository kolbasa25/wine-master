import os
import argparse
import pandas as pd
from collections import defaultdict
from datetime import datetime
from http.server import HTTPServer, SimpleHTTPRequestHandler

from jinja2 import Environment, FileSystemLoader, select_autoescape


def get_year_word(years_count):
    if 11 <= years_count % 100 <= 14:
        return 'лет'

    last_digit = years_count % 10

    if last_digit == 1:
        return 'год'
    if 2 <= last_digit <= 4:
        return 'года'

    return 'лет'


def get_file_path():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        '--data-path',
        help='Путь к Excel-файлу с данными',
        default=os.getenv('DATA_PATH', 'wine3.xlsx')
    )
    args = parser.parse_args()
    return args.data_path


def main():
    data_path = get_file_path()

    foundation_year = 1920
    current_year = datetime.now().year
    winery_age = current_year - foundation_year
    year_word = get_year_word(winery_age)

    excel_data = pd.read_excel(data_path).fillna('')
    wines = excel_data.to_dict(orient='records')

    wines_by_category = defaultdict(list)

    for wine in wines:
        category = wine.pop('Категория')
        wines_by_category[category].append(wine)

    jinja_environment = Environment(
        loader=FileSystemLoader('.'),
        autoescape=select_autoescape(['html', 'xml'])
    )

    template = jinja_environment.get_template('template.html')

    rendered_page = template.render(
        winery_age=winery_age,
        year_word=year_word,
        wines_by_category=dict(wines_by_category)
    )

    with open('index.html', 'w', encoding='utf8') as file:
        file.write(rendered_page)

    server = HTTPServer(('0.0.0.0', 8000), SimpleHTTPRequestHandler)
    server.serve_forever()


if __name__ == '__main__':
    main()