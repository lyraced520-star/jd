import copy
from openai import OpenAI
import uuid
import os
import json
import re


# from demo.key import gw_api_key, gw_base_url
os.environ["OPENAI_API_KEY"] = "bfa57f82-41fc-49a7-aadf-edc937df3f97"
# url无需添加具体接口的后缀，openai的sdk会自动补全
# 若是通过http方式调用则需要完整的接口url
os.environ["OPENAI_API_BASE"] = "http://gpt-proxy.jd.com/gateway/common"


class openai_config:
    url = "http://gpt-proxy.jd.com/gateway/azure"
    key = "bfa57f82-41fc-49a7-aadf-edc937df3f97"
    model =  "gpt-4-1106-preview" # "gpt-3.5-turbo-0613" # "gpt-4-1106-preview"   ,
    temperature =  0.95
    
    chat_with_user_message = [
        {"role": "system", "content": "你是一个智能问答助手，用户会问你一些问题，请根据情况回答"}
    ]
    functions = [
    {
		# "description": "用户询问的是和健康（身体，疾病，症状，健康，药物）相关或可能与健康（身体，疾病，症状，健康，药物）相关的问题，包括但不限于可能和以下内容相关的话题：健康咨询，健康状况，保健，疾病，疾病名称，症状（如：描述自己或他人的症状，描述自己或他人的年龄性别等信息），描述症状或身体情况（如：描述身体症状或“人口统计-年龄、性别等”特征后询问属于什么疾病），药物信息，能否用药（如：描述身体症状或“人口统计-年龄、性别等”特征后询问能否用药），用/吃药后的效果（如：描述身体症状或特征后询问服药后的效果 = 有疾病或症状能否用药、婴儿/小孩/大人/老人/孕妇等能否用药），问诊/诊断（如：描述身体症状或“人口统计-年龄、性别等”特征后询问是什么疾病）建议用什么药，建议购买多少（单位、价格）药物，和就医等", 
        "description": "用户询问的是和健康（身体，疾病，症状，健康，药物）相关的问题，包括但不限于可能和以下内容相关的话题：健康咨询，健康状况，保健，疾病，疾病名称，症状（如：描述自己或他人的症状，描述自己或他人的年龄性别等信息），描述症状或身体情况（如：描述身体症状或“人口统计-年龄、性别等”特征后询问属于什么疾病），药物信息，能否用药（如：描述身体症状或“人口统计-年龄、性别等”特征后询问能否用药），用/吃药后的效果（如：描述身体症状或特征后询问服药后的效果 = 有疾病或症状能否用药、婴儿/小孩/大人/老人/孕妇等能否用药），问诊/诊断（如：描述身体症状或“人口统计-年龄、性别等”特征后询问是什么疾病）建议用什么药，建议购买多少（单位、价格）药物，和就医等", 
		"name": "chat_with_health_question",
		"parameters": {
		}
	},
    {
		"description": "用户询问的是用药提醒，分配服用药量，是否用药确认，携带什么药物，用药规则，药物日志，治疗计划（变更），药物预算，每日用药信息等相关的问题",
		"name": "medicine_statistics",
		"parameters": {
		}
	},
    {
		"description": "用户询问的是查看某项量化的身体体征和健康指标（如：体温，心率，心电，血压，血氧，血氧饱和度，呼吸率，血糖等）相关的问题",
		"name": "health_indicator_question",
		"parameters": {
		}
	},
    {
		"description": "用户询问的是查看过往总结的身体健康数据报告相关的问题",
		"name": "health_report_question",
		"parameters": {
		}
	},
    {
		"description": "用户询问的是查看睡眠指标，睡眠情况，和睡眠衍生的数据（如：睡眠监控记录，睡眠报告，睡眠数据分析等）相关的问题",
		"name": "sleep_question",
		"parameters": {
		}
	}, 
    {
		"description": "用户询问的是如果睡眠有问题的话该怎么办（如：如何提高睡眠质量，如何减少睡眠问题，如何解决睡眠问题），或发现某些睡眠指标不好该怎么办相关的问题",
		"name": "sleep_problem_question",
		"parameters": {
		}
	}, 
    ]

def open_ai_sdk(chat_with_user_message):
    client = OpenAI(
        api_key=os.environ["OPENAI_API_KEY"],
        base_url=os.environ["OPENAI_API_BASE"],
    )
    unique_request_id_sq = str(uuid.uuid4())
    # 此处传入headers中的Authorization 与在client传api_key是一样的
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {os.environ['OPENAI_API_KEY']}",
        "x-ms-client-request-id": unique_request_id_sq,

    }
    print("unique_request_id_sq")
    print(unique_request_id_sq)

    # chat_with_user_message = copy.deepcopy(openai_config.chat_with_user_message)
    # chat_with_user_message.append({"role": "user", "content": user_input})
    
    # 本示例为请求聊天完成接口，如果需要请求别的接口请修改
    response = client.chat.completions.create(
        model="gpt-4o",
        messages=chat_with_user_message,
        temperature=0.5,
        max_tokens=50,
        top_p=1,
        frequency_penalty=0,
        presence_penalty=0,
        stream=False,

        functions=openai_config.functions,
        function_call="auto",
        # 入参时erp改为不必填 但如果输入了erp会校验erp是否真实存在，输入erp与计费相关（不输入则使用申请人erp结算），如果输入erp不对调用会报错哦
        # extra_body={"erp": "python"}
        # 请求头
        extra_headers=headers

    )
    function_name = ""
    # 解析response得到function_name
    function_call_match = re.search(r"function_call=(FunctionCall\(.*?\))", str(response))
    if function_call_match:
        function_call_content = function_call_match.group(1)
        name_match = re.search(r"name='([^']*)'", function_call_content)
        if name_match:
            function_name = name_match.group(1)
    return function_name


if __name__ == '__main__':
    # print(open_ai_sdk("我饿了"))

    # 先导入json文件
    data = []
    with open('chat_health.json', 'r', encoding='utf-8') as file:
        dataset = json.load(file)

    # 处理对话 单轮直接调用  多轮预处理一下
    def process_sentence(sentence):
        chat_with_user_message = []
        if '\n' in sentence:
            parts = sentence.split('\n')
            chat = []
            for part in parts:
                if part.startswith("用户:"):
                    chat = part[3:]
                    chat_with_user_message.append({"role": "user", "content": chat})
                    chat = []
                if part.startswith("机器人:"):
                    chat = part[4:]
                    chat_with_user_message.append({"role": "assistant", "content": chat})
                    chat = []
        else:
            chat_with_user_message.append({"role": "user", "content": sentence})
        return chat_with_user_message


    # # 第一组: chat_health.json
    # chat_new = []
    # for data in dataset:
    #     chat_with_user_message = process_sentence(data["dialog"])
    #     function_name = open_ai_sdk(chat_with_user_message)
    #     if function_name == "chat_with_health_question":
    #         print("chat_with_health_question")
    #         print(data["dialog"])
    #         # 写入新的过滤好的数据的文件 chat_health_new.json
    #         chat_new.append(data)
    # with open('chat_health_new.json', 'w', encoding='utf-8') as f:
    #     json.dump(chat_new, f, ensure_ascii=False, indent=4)
    # print("健康问题-数据已成功写入")


    # # 第二组: medicine_ask_data_2.json
    # data2 = []
    # with open('medicine_ask_data_2.json', 'r', encoding='utf-8') as file:
    #     dataset2 = json.load(file)
    
    # chat_new2 = []
    # for data in dataset2:
    #     chat_with_user_message = process_sentence(data["dialog"])
    #     function_name = open_ai_sdk(chat_with_user_message)
    #     if function_name == "medicine_statistics":
    #         print("medicine_statistics")
    #         print(data["dialog"])
    #         chat_new2.append(data)
    # with open('medicine_statistics_new.json', 'w', encoding='utf-8') as f:
    #     json.dump(chat_new2, f, ensure_ascii=False, indent=4)
    # print("用药-数据已成功写入")


    # # 第三组: healthy_indicator.json
    # data3 = []
    # with open('healthy_indicator.json', 'r', encoding='utf-8') as file:
    #     dataset3 = json.load(file)
    
    # chat_new3 = []
    # for data in dataset3:
    #     chat_with_user_message = process_sentence(data["dialog"])
    #     function_name = open_ai_sdk(chat_with_user_message)
    #     if function_name == "health_indicator_question":
    #         print("health_indicator_question")
    #         print(data["dialog"])
    #         chat_new3.append(data)
    # with open('health_indicator_question_new.json', 'w', encoding='utf-8') as f:
    #     json.dump(chat_new3, f, ensure_ascii=False, indent=4)
    # print("健康指标-数据已成功写入")


    # # 第四组: healthy_report.json
    # data4 = []
    # with open('healthy_report.json', 'r', encoding='utf-8') as file:
    #     dataset4 = json.load(file)
    
    # chat_new4 = []
    # for data in dataset4:
    #     chat_with_user_message = process_sentence(data["dialog"])
    #     function_name = open_ai_sdk(chat_with_user_message)
    #     if function_name == "health_report_question":
    #         print("health_report_question")
    #         print(data["dialog"])
    #         chat_new4.append(data)
    # with open('health_report_question_new.json', 'w', encoding='utf-8') as f:
    #     json.dump(chat_new4, f, ensure_ascii=False, indent=4)
    # print("健康报告-数据已成功写入")


    # # 第五组: sleep_data.json
    # data5 = []
    # with open('sleep_data.json', 'r', encoding='utf-8') as file:
    #     dataset5 = json.load(file)
    
    # chat_new5 = []
    # for data in dataset5:
    #     chat_with_user_message = process_sentence(data["dialog"])
    #     function_name = open_ai_sdk(chat_with_user_message)
    #     if function_name == "sleep_question":
    #         print("sleep_question")
    #         print(data["dialog"])
    #         chat_new5.append(data)
    # with open('sleep_question_new.json', 'w', encoding='utf-8') as f:
    #     json.dump(chat_new5, f, ensure_ascii=False, indent=4)
    # print("睡眠-数据已成功写入")


    # # 第六组（数据生成未实施）
    # data6 = []
    # with open('???', 'r', encoding='utf-8') as file:
    #     dataset6 = json.load(file)
    
    # chat_new6 = []
    # for data in dataset6:
    #     chat_with_user_message = process_sentence(data["dialog"])
    #     function_name = open_ai_sdk(chat_with_user_message)
    #     if function_name == "sleep_problem_question":
    #         print("sleep_problem_question")
    #         print(data["dialog"])
    #         chat_new6.append(data)
    # with open('sleep_problem_question_new.json', 'w', encoding='utf-8') as f:
    #     json.dump(chat_new6, f, ensure_ascii=False, indent=4)
    # print("睡眠问题-数据已成功写入")


    # chat_health 切分
    chat_chat = []
    chat_medicine = []
    chat_indicator = []
    chat_report = []
    chat_sleep_data = []
    chat_sleep_problem = []
    cnt = 0
    for data in dataset:
        chat_with_user_message = process_sentence(data["dialog"])
        function_name = open_ai_sdk(chat_with_user_message)
        if function_name == "chat_with_health_question":
            print("chat_with_health_question")
            print(data["dialog"])
            chat_chat.append(data)
        elif function_name == "medicine_statistics":
            print("medicine_statistics")
            print(data["dialog"])
            chat_medicine.append(data)
        elif function_name == "health_indicator_question":
            print("health_indicator_question")
            print(data["dialog"])
            chat_indicator.append(data)
        elif function_name == "health_report_question":
            print("health_report_question")
            print(data["dialog"])
            chat_report.append(data)
        elif function_name == "sleep_question":
            print("sleep_question")
            print(data["dialog"])
            chat_sleep_data.append(data)
        elif function_name == "sleep_problem_question":
            print("sleep_problem_question")
            print(data["dialog"])
            chat_sleep_problem.append(data)
        else:
            print("chat_with_health_question")
            print(data["dialog"])
            chat_chat.append(data)
    with open('chat_chat.json', 'w', encoding='utf-8') as f:
        json.dump(chat_chat, f, ensure_ascii=False, indent=4)
    with open('chat_medicine.json', 'w', encoding='utf-8') as f:
        json.dump(chat_medicine, f, ensure_ascii=False, indent=4)
    with open('chat_indicator.json', 'w', encoding='utf-8') as f:
        json.dump(chat_indicator, f, ensure_ascii=False, indent=4)
    with open('chat_report.json', 'w', encoding='utf-8') as f:
        json.dump(chat_report, f, ensure_ascii=False, indent=4)
    with open('chat_sleep_data.json', 'w', encoding='utf-8') as f:
        json.dump(chat_sleep_data, f, ensure_ascii=False, indent=4)
    with open('chat_sleep_problem.json', 'w', encoding='utf-8') as f:
        json.dump(chat_sleep_problem, f, ensure_ascii=False, indent=4)
    print("数据已切分&成功写入")