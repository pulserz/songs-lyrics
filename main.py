import collections
from pprint import pprint
import requests
from bs4 import BeautifulSoup

def extract_lyrics(url, word_length=5):
    print(f"fetching lyrics for {url}...")
    r = requests.get(url)
    soup = BeautifulSoup(r.content, "html.parser")

    # Prendre le premier div Lyrics
    lyrics_div = soup.find("div", class_=lambda x: x and "Lyrics" in (x or ""))

    if not lyrics_div:
        return []

     # Récupérer toutes les lignes
    all_lyrics = list(lyrics_div.stripped_strings)

    # Trouver l'index de "Contributor" et "Embed"
    start_index = 0
    end_index = len(all_lyrics)

    for i, line in enumerate(all_lyrics):
        if "Contributor" in line:
            start_index = i + 1
        if "Embed" in line:
            end_index = i
            break

    # Prendre seulement entre les deux
    cleaned_lyrics = all_lyrics[start_index:end_index]

    # Splitter les mots et filtrer
    all_words = []
    for sentence in cleaned_lyrics:
        for word in sentence.split(" "):
            if len(word) > word_length and ("[" not in word and "]" not in word):
                clean_word = word.strip(",.").lower()
                all_words.append(clean_word)

    return all_words


def get_all_urls():
    page_number = 1
    links = []
    while True:
        r = requests.get(f"https://genius.com/api/artists/29743/songs?page={page_number}&sort=popularity")
        print(f"fetching page {page_number}")
        if r.status_code == 200:
            response = r.json().get("response", {})
            next_page = response.get("next_page")

            songs = response.get("songs", [])
            links.extend([song.get("url") for song in songs])
            page_number += 1

            if not next_page:
                print("No more pages to fetch")
                break

    return links


def get_all_words():
    urls = get_all_urls()
    words = []
    for url in urls:
        lyrics = extract_lyrics(url=url)
        words.extend(lyrics)

    counter = collections.Counter(words)
    most_common_words = counter.most_common(15)
    pprint(most_common_words)


if __name__ == "__main__":
    get_all_words()
    #print(get_all_urls())
    #lyrics = extract_lyrics(url="https://genius.com/K-maro-les-freres-existent-encore-lyrics")

    #print("\n".join(lyrics))