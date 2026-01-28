import json
import csv
import os
from datetime import datetime
from constants import *


class DataManager:
    def __init__(self):
        pass

    def save_score(self, player_name, score, level):
        data = {
            "player_name": player_name,
            "score": score,
            "level": level,
            "date": datetime.now().isoformat()
        }

        if not os.path.exists(SAVE_FILE):
            with open(SAVE_FILE, 'w') as f:
                json.dump({"high_scores": [data]}, f, indent=2)
        else:
            with open(SAVE_FILE, 'r+') as f:
                all_data = json.load(f)
                high_scores = all_data.get("high_scores", [])
                high_scores.append(data)
                high_scores.sort(key=lambda x: x["score"], reverse=True)
                high_scores = high_scores[:MAX_HIGH_SCORES]
                all_data["high_scores"] = high_scores
                f.seek(0)
                json.dump(all_data, f, indent=2)
                f.truncate()

        self.export_to_csv()

    def export_to_csv(self):
        try:
            with open(SAVE_FILE, 'r') as f:
                data = json.load(f)

            with open(SCORES_FILE, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(["Имя", "Счет", "Уровень", "Дата"])

                for score in data.get("high_scores", []):
                    writer.writerow([
                        score["player_name"],
                        score["score"],
                        score["level"],
                        score["date"]
                    ])
        except:
            pass

    def get_high_scores(self):
        try:
            with open(SAVE_FILE, 'r') as f:
                data = json.load(f)
                return data.get("high_scores", [])
        except:
            return []