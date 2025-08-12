# -*- coding: utf-8 -*-
import json
import time
import os
import re
import requests
from sklearn.metrics import accuracy_score, f1_score
from tqdm import tqdm
import argparse

def send_request(url, testdata, use_multi=False):
    headers = {"content-type": "application/json"}
    start_time = time.time()
    response = requests.post(url, json=testdata, headers=headers, stream=True, timeout=(10, 30))
    end_time = time.time()
    latency = end_time - start_time

    if response.status_code == 200 and response.headers.get("function_call") == "True":
        for line in response.iter_lines(decode_unicode=True):
            if line:
                parsed_json = json.loads(line)
                if use_multi:
                    if parsed_json['choices'][0]['message']['function_call']['arguments'].get('task_name', None) is not None:
                        task_name = parsed_json['choices'][0]['message']['function_call']['arguments'].get('task_name', None)
                        func_name = parsed_json['choices'][0]['message']['function_call']['name']
                        return f"{task_name}${func_name}"
                else:
                    if parsed_json['choices'][0]['message']['function_call']['arguments'].get('task_name', None) is not None:
                        return parsed_json['choices'][0]['message']['function_call']['arguments']['task_name']
                return parsed_json['choices'][0]['message']['function_call']['name']

    else:
        return None

def evaluate_model(url, test_file, eval_set):
    y_true = []
    y_pred = []

    with open(test_file, 'r', encoding='utf-8') as file:
        lines = file.readlines()
        for line in tqdm(lines, desc="Processing test cases", unit="case"):
            line = line.strip()
            if not line:
                continue

            real_label = test_file.split("/")[-1].replace(".txt", "")  # Extract the label from file name
            y_true.append(real_label)
            time_ = int(time.time() * 1000)

            if eval_set == "double":
                pattern = r'\$([^{}]+)'
                result = re.findall(pattern, line)
                input_data = {
                    "id": "caf26c64-dabc-41d6-b1e2-5ce48699601f",
                    "request_type": "voice",
                    "messages": [
                        {
                            "content": str(result[0]),
                            "time": time_,
                            "role": "user",
                            "userId": "jqzx-cs1",
                            "patientId": "13003188393868",
                            "robotId": "D995BD_DCD87C3E7513",
                            "business": False,
                            "workflowId": None
                        },
                        {
                            "content": str(result[1]),
                            "time": time_ + 1,
                            "role": "user",
                            "userId": "jqzx-cs1",
                            "patientId": "13003188393868",
                            "robotId": "D995BD_DCD87C3E7513",
                            "business": False,
                            "workflowId": None
                        },
                    ],
                }
            elif eval_set == "single":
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

            predicted_label = send_request(url, input_data)
            if predicted_label:
                y_pred.append(predicted_label)
            else:
                y_pred.append("unknown")

            if predicted_label != real_label:
                print(f"{line}, {real_label} | {predicted_label}")

    accuracy = accuracy_score(y_true, y_pred)
    f1 = f1_score(y_true, y_pred, average='weighted')

    print(f"Eval {real_label}: Accuracy: {accuracy:.4f} F1 Score: {f1:.4f}")

    return real_label, {
            "accuracy": accuracy,
            "f1": f1
            }

def evaluate_multi(url, test_file, eval_set):
    test_dataset = {}
    with open(test_file, 'r', encoding='utf-8') as file:
        lines = file.readlines()
        for line in tqdm(lines, desc="Processing test cases", unit="case"):
            line = line.strip()
            if not line:
                continue
            pattern = r'\$([^{}]+)'
            result = re.findall(pattern, line)
            real_label = result[-1]

            if test_dataset.get(real_label, None) is None:
                test_dataset[real_label] = []
            else:
                test_dataset[real_label].append({
                    "0": result[0],
                    "1": result[1],
                })

    y_true = []
    y_pred = []

    for key in test_dataset:
        value = test_dataset[key]
        y_true.append(key)
        time_ = int(time.time() * 1000)
        input_data = {
            "id": "caf26c64-dabc-41d6-b1e2-5ce48699601f",
            "request_type": "voice",
            "messages": [
                {
                    "content": str(value[0]),
                    "time": time_,
                    "role": "user",
                    "userId": "jqzx-cs1",
                    "patientId": "13003188393868",
                    "robotId": "D995BD_DCD87C3E7513",
                    "business": False,
                    "workflowId": None
                },
                {
                    "content": str(value[1]),
                    "time": time_ + 1,
                    "role": "user",
                    "userId": "jqzx-cs1",
                    "patientId": "13003188393868",
                    "robotId": "D995BD_DCD87C3E7513",
                    "business": False,
                    "workflowId": None
                },
            ],
        }
        predicted_label = send_request(url, input_data, use_multi=True)
        if predicted_label:
            y_pred.append(predicted_label)
        else:
            y_pred.append("unknown")

        if predicted_label != real_label:
            print(f"{line}, {real_label} | {predicted_label}")
        
    accuracy = accuracy_score(y_true, y_pred)
    f1 = f1_score(y_true, y_pred, average='weighted')  # Use weighted F1 score for imbalanced data

    print(f"Eval {real_label}: Accuracy: {accuracy:.4f} F1 Score: {f1:.4f}")

    return real_label, {
            "accuracy": accuracy,
            "f1": f1
            }


def save_eval_info(eval_info, eval_file_path):
    with open(eval_file_path, 'w', encoding='utf-8') as f:
        json.dump(eval_info, f, indent=4, ensure_ascii=False)


def load_eval_info(eval_file_path):
    if os.path.exists(eval_file_path):
        with open(eval_file_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    else:
        return {}

def main():
    eval_file_path = f'eval_{args.eval_set}.json'
    eval_info = load_eval_info(eval_file_path)

    if args.eval_set == "multi":
        evaluate_multi(args.url, args.dataset_dir, args.eval_set)
    else:
        test_files = [os.path.join(args.dataset_dir, f) for f in os.listdir(args.dataset_dir) if f.endswith('.txt')]
        for idx , test_file in zip(range(len(test_files)), test_files):

            print(f"Processing {idx} / {len(test_files)}")

            test_name = test_file.split("/")[-1].replace(".txt", "")
            if args.resume and test_name in eval_info:
                continue

            key, eval_res = evaluate_model(args.url, test_file, args.eval_set)
            eval_info[key] = eval_res.copy()
            save_eval_info(eval_info, eval_file_path)



if __name__ == '__main__':
    parser = argparse.ArgumentParser(description="Eval script with optional arguments.")
    parser.add_argument('--resume', action='store_true', help='Resume the eval process.')
    parser.add_argument('--eval_set', type=str, choices=['single', 'double', 'multi'], default='single',
                        help="Select the evaluation dataset: 'single' for single-round, 'double' for pre-script, and 'multi' for multiple option choice.")
    parser.add_argument('--url', type=str, required=False, default="http://116.198.47.236:17961/stream_chat",
                        help="Specify the URL to be used during the eval process.")
    parser.add_argument('--dataset_dir', type=str, required=False, default="eval_data/Q4意图识别测试集/单轮对话",)
    args = parser.parse_args()

    if args.eval_set=='double':
        args.dataset_dir = "eval_data/Q4意图识别测试集/前置话术-两轮对话"
    elif args.eval_set=='multi':
        args.dataset_dir = "eval_data/Q4意图识别测试集/前置话术-确认否认类别.txt"

    print(f"Resume Evaluation: {args.resume}")
    print(f"Evaluation Set: {args.eval_set}")

    main()
