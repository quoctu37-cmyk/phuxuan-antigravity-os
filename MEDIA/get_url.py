import sys
import io
import urllib.request
import json

if sys.platform.startswith('win'):
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', write_through=True)
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', write_through=True)

def run():
    url = 'https://archive.org/metadata/2-phut-hon-prod-by-mouse-t-phao-wack-mouse-t-top-v-pop-remix-hot-nhat-2020-v.-a-'
    res = json.loads(urllib.request.urlopen(url).read().decode('utf-8'))
    mp3_files = [f['name'] for f in res['files'] if f['name'].endswith('.mp3')]
    print("Files found:")
    for f in mp3_files:
        print(f)

if __name__ == "__main__":
    run()
