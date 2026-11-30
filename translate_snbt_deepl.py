import os
import re
import requests

DEEPL_API_KEY = os.environ.get("DEEPL_API_KEY")
if not DEEPL_API_KEY:
    raise SystemExit("Set the DEEPL_API_KEY environment variable first.")
INPUT_DIR = "quests_original"
OUTPUT_DIR = "quests_uk"

os.makedirs(OUTPUT_DIR, exist_ok=True)

def translate_text(text, source_lang="EN", target_lang="UK"):
    if not text.strip():
        return text
    url = "https://api-free.deepl.com/v2/translate"
    data = {
        "text": text,
        "source_lang": source_lang,
        "target_lang": target_lang
    }
    try:
        response = requests.post(url, data=data, headers={"Authorization": f"DeepL-Auth-Key {DEEPL_API_KEY}"}, timeout=30)
        result = response.json()
        return result["translations"][0]["text"]
    except Exception as e:
        print("❌ Помилка перекладу:", e)
        return text

# 🔍 Знаходимо description-блоки з кількома рядками
pattern = re.compile(r'description\s*:\s*\[(.*?)\]', re.DOTALL)

for root, _, files in os.walk(INPUT_DIR):
    for file in files:
        if not file.endswith(".snbt"):
            continue

        input_path = os.path.join(root, file)
        rel_path = os.path.relpath(input_path, INPUT_DIR)
        output_path = os.path.join(OUTPUT_DIR, rel_path)
        os.makedirs(os.path.dirname(output_path), exist_ok=True)

        with open(input_path, "r", encoding="utf-8") as f:
            data = f.read()

        def replacer(match):
            block = match.group(1)

            # знайдемо всі рядки в лапках
            lines = re.findall(r'"(.*?)"', block, re.DOTALL)
            translated_lines = []

            for line in lines:
                if line.strip() == "":
                    # залишаємо порожній рядок
                    translated_lines.append('""')
                    continue

                translated = translate_text(line)
                print(f"🔤 {line[:40]}... → {translated[:40]}...")
                translated_lines.append(f'"{translated}"')

            # зберігаємо оригінальні відступи
            return "description: [\n\t\t\t" + "\n\t\t\t".join(translated_lines) + "\n\t\t]"

        translated_data = re.sub(pattern, replacer, data)

        with open(output_path, "w", encoding="utf-8") as f:
            f.write(translated_data)

print("\n✅ Усі SNBT файли перекладено! Збережено у:", OUTPUT_DIR)
