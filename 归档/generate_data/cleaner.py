import json


# input_json_path = 'test_data.json'
input_json_path = 'test_data_with_1st_intent_3.0.json'
with open(input_json_path, 'r', encoding='utf-8') as file:
    data = json.load(file)

filtered_data = [item for item in data if "#" not in item["input"]]

for item in filtered_data:
    if 'input' in item:
        item['input'] = item['input'].split('-')[0]

# output_json_path = 'test_data.json'
output_json_path = 'test_data_with_1st_intent_3.0.json'
with open(output_json_path, 'w', encoding='utf-8') as file:
    json.dump(filtered_data, file, ensure_ascii=False, indent=4)

print("处理完成")
