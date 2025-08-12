# -*- coding: utf-8 -*-
import json
import time
import os
import requests
from sklearn.metrics import accuracy_score, f1_score
from tqdm import tqdm

def send_request(url, testdata):
    headers = {"content-type": "application/json"}
    start_time = time.time()
    response = requests.post(url, json=testdata, headers=headers, stream=True, timeout=(10, 30))
    end_time = time.time()
    latency = end_time - start_time

    # print(f"\n[Response Headers]: {response.headers}")
    # print(f"[Latency]: {latency:.4f} seconds")

    if response.status_code == 200 and response.headers.get("function_call") == "True":
        for line in response.iter_lines(decode_unicode=True):
            if line:
                parsed_json = json.loads(line)
                # formatted_json = json.dumps(parsed_json, indent=4, ensure_ascii=False)
                # print(formatted_json)
                return parsed_json['choices'][0]['message']['function_call']['name']
    else:
        return None

def evaluate_model(url, test_file):
    y_true = []
    y_pred = []

    with open(test_file, 'r', encoding='utf-8') as file:
        lines = file.readlines()
        for line in tqdm(lines, desc="Processing test cases", unit="case"):
            line = line.strip()
            if not line:
                continue

            # Real label (assuming file name indicates the label)
            real_label = test_file.split("/")[-1].replace(".txt", "")  # Extract the label from file name
            y_true.append(real_label)

            # Prepare input data
            time_ = int(time.time() * 1000)
            input_data = {
                "id": "caf26c64-dabc-41d6-b1e2-5ce48699601f",
                "request_type": "voice",
                "messages": [
                    {
                        "content": line,
                        "time": time_,
                        "role": "user",
                        "userId": "jqzx-cs1",
                        "patientId": "13003188393868",
                        "robotId": "D995BD_DCD87C3E7513",
                        "business": False,
                        "workflowId": None
                    },
                ],
            }

            # Get prediction
            predicted_label = send_request(url, input_data)
            if predicted_label:
                y_pred.append(predicted_label)
            else:
                y_pred.append("unknown")  # Add a default value for failed predictions

            if predicted_label != real_label:
                print(line)
    # Compute metrics
    accuracy = accuracy_score(y_true, y_pred)
    f1 = f1_score(y_true, y_pred, average='weighted')  # Use weighted F1 score for imbalanced data

    print(f"Eval {real_label}: Accuracy: {accuracy:.4f} F1 Score: {f1:.4f}")

    return real_label, {
            "accuracy": accuracy,
            "f1": f1
            }

# 保存评估结果到本地 JSON 文件
def save_eval_info(eval_info):
    with open(eval_file_path, 'w', encoding='utf-8') as f:
        json.dump(eval_info, f, indent=4, ensure_ascii=False)

# 读取或初始化评估结果字典
def load_eval_info():
    if os.path.exists(eval_file_path):
        with open(eval_file_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    else:
        # 如果文件不存在，初始化一个空的字典
        return {}

if __name__ == '__main__':
    # Define the URL and test file path
    url = "http://116.198.47.236:17961/stream_chat"
    test_folder = "/Users/shiyuze1/Downloads/inputs"  # Path to test files folder

    # test_file = "eval_data/function_call_inputs/ABNORMAL_HEALTH_DATA.txt"  # Replace with your actual test file path
    test_files = [os.path.join(test_folder, f) for f in os.listdir(test_folder) if f.endswith('.txt')]

    eval_file_path = 'eval_info.json'
    eval_info = load_eval_info()

    for idx , test_file in zip(range(len(test_files)), test_files):
        # Evaluate the model
        print(f"Processing {idx} / {len(test_files)}")

        test_name = test_file.split("/")[-1].replace(".txt", "")

        if test_name == 'DELAY_TASK':
            key , eval_res = evaluate_model(url, test_file)
            print(eval_res)
        # if test_name in eval_info:
        #     if eval_info[test_name]["f1"] >= 0.0:
        #         continue

        # key , eval_res = evaluate_model(url, test_file)
        # eval_info[key] = eval_res.copy()
        # save_eval_info(eval_info)
