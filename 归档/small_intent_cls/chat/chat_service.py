import os
import sys
import time
import subprocess
import threading
import json
import logging
import requests
from pathlib import Path
root_path = Path(__file__).parent.parent.absolute()
sys.path.append(str(root_path))
from chat.logger import init_logger
from chat.config import load_config
from flask import Flask, Response, jsonify, request
import argparse
from chat.intent_cls import Intent

app = Flask(__name__)


def parse_args():
    parser = argparse.ArgumentParser(description="意图识别服务")
    parser.add_argument('--config', type=str, default='config/default_cfg.yaml', help='config file path')
    return parser.parse_args()


class ChatService(object):
    def __init__(self, cfg):
        super(ChatService, self).__init__()
        self.cfg = cfg
        self.lock = threading.Lock()
        self.intent_cls = Intent()

    def process_request(self, request_data):
        headers = {
            'Content-Type': 'text/event-stream',
            'Cache-Control': 'no-cache',
            'X-Accel-Buffering': 'no',
            'function_call': 'True',
        }
        try:
            request_id = request_data.get("id")
            request_type = request_data.get("request_type")
            messages = request_data.get("messages")
        except Exception as e:
            logger.info(f"[ERROR] Invalid request data | {e}")
            return jsonify({"error": "Invalid request data"}), 400

        if request_type == "voice" and len(messages) == 0:
            logger.info("[ERROR] Incorrect messages")
            return jsonify({"error": "Incorrect messages", "messages": messages}), 400

        input_text = max(messages, key=lambda x: x['time'])['content']
        # 对话历史
        dialog_list = list(map(
            lambda x: f"{x['role']}: {x['content']}",
            sorted(messages, key=lambda x: x['time'])
        ))
        logger.info(f"[Received]| request_id={request_id}, request_type={request_type}, dialog_list={input_text}")

        function_calling_str = request_data.get('function_calling')
        if function_calling_str is not None:
            logger.info("[RE-ASK] function_calling_str:%s", str(function_calling_str))

        # 天气链路第二次请求意图识别模型时会返回给kuplus一个chat，里边是封装好的system prompt，准备返回kuplus让他调用gpt4o闲聊
        # func_call_json = {"name": "chat", "arguments": {"chat_type": "chat", "rag_result": ""}}

        if request_type != "voice" and request_type != "chat_recover":
            logger.info(f"[ERROR] Incorrect request_type, {request_type}")
            return jsonify({"error": "Incorrect request_type", "request_type": request_type}), 400

        if request_type == "voice":
            # TODO function_calling_str 处理

            with self.lock:
                choices = self.intent_cls.predict(input_text, messages, dialog_list)
                func_format_ret = {
                    "id": request_id,
                    "choices": choices
                }
                logger.info(
                    f"[Sending] | request_id={request_id}, request_type={request_type}, func={func_format_ret}"
                )
                return Response(json.dumps(func_format_ret), mimetype="text/event-stream", headers=headers)

        logger.info(f"[ERROR] Incorrect request_type, {request_type}")
        return jsonify({"error": "Incorrect request_type", "request_type": request_type}), 400

    def transfer(self, data):
        headers = {"content-type": "application/json"}
        cloud_response = requests.post(config['service_url'], json=data, headers=headers)
        if cloud_response.status_code != 200:
            logger.error(f"Cloud service returned status code {cloud_response.status_code}")
            return jsonify({'error': 'Error from cloud service', 'status_code': cloud_response.status_code}), 502
        response_data = cloud_response.json()
        logger.info(f"Received data from cloud service: {response_data}")
        return jsonify(response_data), 200


@app.route("/stream_chat", methods=["POST"])
def handle_intent():
    try:
        data = request.get_json()
        if not data:
            logger.error("[ERROR] No JSON data provided")
            return jsonify({"error": "No JSON data provided"}), 400

        intent_result = chat_service.process_request(data)

        return intent_result

    except requests.exceptions.RequestException as e:
        logger.exception("Error while communicating with cloud service.")
        return jsonify({'error': 'Failed to connect to cloud service', 'details': str(e)}), 503
    except ValueError:
        logger.exception("Invalid JSON received from cloud service.")
        return jsonify({'error': 'Invalid JSON received from cloud service'}), 502
    except Exception as e:
        logger.exception("An unexpected error occurred.")
        return jsonify({'error': 'An unexpected error occurred', 'details': str(e)}), 500


if __name__ == '__main__':

    args = parse_args()
    config = load_config(root_path, args.config)
    config['root_path'] = root_path
    logger = init_logger(config)

    chat_service = ChatService(config)

    app.logger.disabled = True
    logging.getLogger('werkzeug').disabled = True

    app.run(host="0.0.0.0", port=config['base_port'], threaded=True)

