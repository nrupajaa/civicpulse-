from modules.translator import init_translation_table, get_translated_titles

init_translation_table()
for lang in ['hi', 'kn', 'ta']:
    result = get_translated_titles(lang)
    print(lang, len(result), 'titles cached')