
import csv
from pathlib import Path


def find_missing_files(expected, actual):
    missing_files = []

    for filename in expected:
        if filename not in actual:
            missing_files.append(filename)

    return missing_files


def main():

    csv_path = Path(__file__).with_name("expected_files.csv")
    delivery_folder = Path(__file__).with_name("delivered")
    output_path = Path(__file__).with_name("missing_files.csv")

    if not csv_path.is_file():
        raise ValueError("納品予定CSVが見つかりません")

    if not delivery_folder.is_dir():
        raise ValueError("納品フォルダが見つかりません")

    expected = []

    with open(csv_path, "r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)

        if reader.fieldnames != ["relative_path"]:
            raise ValueError("CSVの列名が正しくありません")

        for row in reader:
            filename = row["relative_path"].strip()

            if filename == "":
                raise ValueError("CSVに空の素材名があります")

            if filename in expected:
                raise ValueError("納品予定が重複しています: " + filename)

            expected.append(filename)

    if len(expected) == 0:
        raise ValueError("納品予定素材が登録されていません")

    actual = []

    for path in delivery_folder.rglob("*"):
        if path.is_file():
            relative_path = path.relative_to(delivery_folder)
            actual.append(relative_path.as_posix())

    missing_files = find_missing_files(expected, actual)

    print("--- 納品チェック結果 ---")

    print("不足素材一覧")

    for filename in missing_files:
        print(filename)

    print("納品予定数", len(expected))
    print("納品済み", len(expected) - len(missing_files))
    print("未納品", len(missing_files))

    if len(missing_files) == 0:
        print("全件納品OK")

    with open(output_path, "w", encoding="utf-8-sig", newline="") as file:
        writer = csv.writer(file)

        writer.writerow(["relative_path", "status"])

        for filename in missing_files:
            writer.writerow([filename, "未納品"])

    print("\n不備リストを出力しました")
    print(output_path)

try:
    main()

except (ValueError, OSError, csv.Error) as error:
    print("エラー:", error)
    print("今回のチェック結果は正常に出力されていません")
