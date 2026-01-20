import os
import re
import time
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, unquote

# === 设置 ===
PAGE_URL = "https://www.filminstitutet.se/sv/se-och-samtala-om-film/cinemateket-stockholm/program/?eventtype=&listtype=text&page=12"
BASE_URL = "https://www.filminstitutet.se"
SAVE_DIR = "ics_page_12"
MERGED_FILE = "merged_page_12.ics"
os.makedirs(SAVE_DIR, exist_ok=True)

# === 工具函数 ===
def slugify(value):
    """将瑞典语或中文标题转换为安全的 ASCII 文件名"""
    value = unquote(value)
    value = value.encode('ascii', 'ignore').decode('ascii')  # 移除非 ASCII 字符
    value = re.sub(r'[^\w\-]+', '_', value)  # 替换非法字符为 _
    return value.strip('_')

def extract_event_blocks(file_path):
    """提取单个 .ics 文件中所有 VEVENT 块，排除非法 GEO 字段"""
    with open(file_path, "r", encoding="utf-8") as f:
        content = f.read()
    events = []
    inside_event = False
    current_event = []

    for line in content.splitlines():
        if line.startswith("GEO:"):
            continue  # 删除非法字段
        if line.strip() == "BEGIN:VEVENT":
            inside_event = True
            current_event = [line]
        elif line.strip() == "END:VEVENT":
            current_event.append(line)
            events.append("\n".join(current_event))
            inside_event = False
        elif inside_event:
            current_event.append(line)
    return events

def merge_all_ics(events_list):
    """写入合并的 .ics 文件"""
    with open(MERGED_FILE, "w", encoding="utf-8") as f:
        f.write("BEGIN:VCALENDAR\nVERSION:2.0\nCALSCALE:GREGORIAN\n")
        for event in events_list:
            f.write(event + "\n")
        f.write("END:VCALENDAR\n")
    print(f"\n✅ Merged {len(events_list)} events into {MERGED_FILE}")

# === 主流程 ===
def main():
    print(f"🔍 Fetching: {PAGE_URL}")
    r = requests.get(PAGE_URL)
    soup = BeautifulSoup(r.text, "html.parser")

    ics_links = []
    for a in soup.find_all("a", href=True):
        href = a["href"]
        if "/filmer/iCal" in href:
            full_url = urljoin(BASE_URL, href)
            ics_links.append(full_url)

    print(f"🔗 Found {len(ics_links)} .ics links\n")

    all_events = []

    for url in ics_links:
        try:
            # 提取电影标题
            title_part = url.split("title=")[-1].split("&")[0] if "title=" in url else ""
            filename = slugify(title_part) or "event_" + str(abs(hash(url)))
            filepath = os.path.join(SAVE_DIR, filename + ".ics")

            # 下载 .ics 文件
            r = requests.get(url)
            with open(filepath, "w", encoding="utf-8") as f:
                f.write(r.text)
            print(f"⬇️ Saved: {filename}.ics")

            # 提取并清洗事件内容
            events = extract_event_blocks(filepath)
            all_events.extend(events)

        except Exception as e:
            print(f"❌ Failed for {url}: {e}")

        time.sleep(0.2)

    # 合并所有事件到一个文件
    merge_all_ics(all_events)

if __name__ == "__main__":
    main()
