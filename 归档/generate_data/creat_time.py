from datetime import datetime, timedelta
import pytz
import time
import re
# import ipdb
# from paddlenlp import Taskflow
import jionlp as jio
# ner = Taskflow("ner")
# print(ner("打电话给王爷爷"))
def get_eight_timestamp():
    utc_time = datetime.now()
    utc_timezone = pytz.timezone('UTC')
    utc_time = utc_timezone.localize(utc_time)
    eight_timezone = pytz.timezone('Asia/Shanghai')
    eight_time = utc_time.astimezone(eight_timezone)
    eight_time_timestamp = time.mktime(eight_time.timetuple())
    return eight_time_timestamp


def process_remind_medicine(text):
    # ipdb.set_trace()
    # 初始化提醒槽位
    reminder_slots = {
        "reminder_cycle": None,
        "reminder_time": None,
        "medicine_name": None
    }
    medicine_list = [
        "药", "中药", "胃药", "消炎药", "降压药", "降糖药", "降脂药", "减肥药",
        "安眠药", "止痛药", "止疼片", "镇痛药", "止咳药", "感冒药", "999感冒灵",
        "感冒颗粒", "感冒冲剂", "感冒胶囊", "板蓝根", "抗病毒", "连花清瘟",
        "白加黑", "康泰克", "感康", "胃舒平", "胃必治", "奥美拉唑", "阿莫西林",
        "头孢", "诺氟沙星", "布洛芬", "阿司匹林"
    ]

    # 提取药品名称
    for medicine in medicine_list:
        if medicine in text:
            reminder_slots["medicine_name"] = medicine
            break

    # 提取 NER 信息
    # ners = ner(text)
    cur_time = get_eight_timestamp()
    try:
        # 使用时间解析工具
        parsed_time = jio.parse_time(text, time_base=cur_time)
        print(parsed_time)
        if parsed_time['type'] == 'time_point':  # 时间点
            extra_time_str = handle_time_point(parsed_time['time'], text, cur_time)
        elif parsed_time['type'] == 'time_period':  # 时间段
            extra_time_str = handle_time_period(parsed_time['time'], text, cur_time)
        elif "过一会" in text or "一会" in text or "等会" in text or "稍后" in text:  # 特殊情况
            extra_time_str = handle_soon_time(cur_time)
        else:
            extra_time_str = None 

        # reminder_slots["reminder_time"] = extra_time_str
        # print(reminder_slots["reminder_time"])
        # # logger.info("提醒时间: {}".format(extra_time_str)
        # 确定提醒周期
        start_date, end_date = handle_reminder_cycle(text, cur_time,extra_time_str)
        reminder_slots["reminder_cycle"] = "{} - {}".format(start_date, end_date)
        # logger.info("开始时间: {}, 结束时间: {}".format(start_date, end_date))
        reminder_slots["reminder_time"] = extra_time_str
    except Exception as e:
        # logger.error(f"时间解析失败: {e}"
        if "过一会" not in text and "一会儿" not in text and "等会儿" not in text and "稍后" not in text and "睡前" not in text:
            reminder_slots["reminder_time"] = None
        else:
            if "睡前" in text:
                reminder_slots["reminder_time"] = '21:00'
                cur_date = datetime.fromtimestamp(cur_time)
                fallback_start_date = cur_date.strftime("%Y-%m-%d")
                fallback_end_date = (cur_date + timedelta(days=6)).strftime("%Y-%m-%d")
                reminder_slots["reminder_cycle"] = "{} - {}".format(fallback_start_date, fallback_end_date)
            else:
                fallback_time, fallback_start_date, fallback_end_date = handle_fallback_time_and_cycle(text, cur_time)
                reminder_slots["reminder_time"] = fallback_time
                reminder_slots["reminder_cycle"] = "{} - {}".format(fallback_start_date, fallback_end_date)
    # print(reminder_slots["reminder_time"])
    return reminder_slots
    # if not reminder_slots["reminder_time"]:
    #     func_call_json = {
    #         "name": "MEDICINE_NAME_INQUIRY",
    #         "arguments": {}
    #     }
    #     return func_call_json
    # func_call_json = {
    #         "name": "REMIND_MEDICNE",
    #         "arguments": reminder_slots
    #     }
    # return func_call_json

def handle_soon_time(cur_time):
    """
    特殊情况处理：针对 '过一会儿' / '一会儿' / '等会儿' / '稍后'
    默认时间为当前时间 + 1 小时
    """
    extra_time = datetime.fromtimestamp(cur_time) + timedelta(hours=1)
    return extra_time.strftime("%H:%M")

def handle_time_point(times, text, cur_time):
    # 提取时间点，times 是一个列表 ['2024-11-22 06:00:00', '2024-11-22 09:59:59']
    cur_time_dt = datetime.fromtimestamp(cur_time)
    start_time = datetime.strptime(times[0], '%Y-%m-%d %H:%M:%S')
    hour = start_time.hour
    minute = start_time.minute
    print(hour)
    time_defaults = {
        "上午": "08:00",
        "中午": "12:00",
        "下午": "14:00",
        "晚上": "18:00",
        "睡前": "21:00",
        "过一会": "当前时间+1小时",
        "稍后": "当前时间+1小时"
    }

    specific_keywords = ["点", ":", "分", "半"]
    vague_keywords = ["上午", "中午", "下午","晚上","睡前"]
    is_specific = any(kw in text for kw in specific_keywords)
    is_vague = any(kw in text for kw in vague_keywords)
    if is_specific and is_vague:
        return start_time.strftime("%H:%M")
    elif not is_specific and is_vague:
        for key, default_time in time_defaults.items():
            if key in text:
                if "当前时间" in default_time:
                    return (datetime.fromtimestamp(cur_time) + timedelta(hours=1)).strftime("%H:%M")
                return default_time

    elif is_specific and not is_vague:
        if 0 <= hour <= 5 or hour == 12:  # 下午时段
            adjusted_time = start_time + timedelta(hours=12)
            return adjusted_time.strftime("%H:%M")

        elif 6 <= hour <= 11:  # 上午时段
            # 当前时间和指定时间的小时差
            if cur_time_dt.hour < hour or (cur_time_dt.hour == hour and cur_time_dt.minute <= minute):
                # 设置时间在当前时间之后，直接使用
                return start_time.strftime("%H:%M")
            else:
                # 设置时间在当前时间之前，推迟到明天的对应时间
                adjusted_time = start_time + timedelta(days=1)
                return adjusted_time.strftime("%H:%M")
    else:
        # 其他时间点，直接返回原始时间
        return start_time.strftime("%H:%M")

def handle_time_period(times, text, cur_time):
    # 提取时间段，times 是一个列表 ['2024-11-22 06:00:00', '2024-11-22 09:59:59']
    cur_time_dt = datetime.fromtimestamp(cur_time)
    times = times['point']['time']
    start_time = datetime.strptime(times[0], '%Y-%m-%d %H:%M:%S')
    hour = start_time.hour
    minute = start_time.minute
    time_defaults = {
        "上午": "08:00",
        "中午": "12:00",
        "下午": "14:00",
        "晚上": "18:00",
        "睡前": "21:00",
        "过一会": "当前时间+1小时",
        "稍后": "当前时间+1小时"
    }
    specific_keywords = ["点", ":", "分", "半"]
    vague_keywords = ["上午", "中午", "下午","晚上","睡前"]
    is_specific = any(kw in text for kw in specific_keywords)
    is_vague = any(kw in text for kw in vague_keywords)
    if is_specific and is_vague:
        return start_time.strftime("%H:%M")
    elif not is_specific and is_vague:
        for key, default_time in time_defaults.items():
            if key in text:
                if "当前时间" in default_time:
                    return (datetime.fromtimestamp(cur_time) + timedelta(hours=1)).strftime("%H:%M")
                return default_time

    elif is_specific and not is_vague:
        if 0 <= hour <= 5 or hour == 12:  # 下午时段
            adjusted_time = start_time + timedelta(hours=12)
            return adjusted_time.strftime("%H:%M")

        elif 6 <= hour <= 11:  # 上午时段
            # 当前时间和指定时间的小时差
            if cur_time_dt.hour < hour or (cur_time_dt.hour == hour and cur_time_dt.minute <= minute):
                # 设置时间在当前时间之后，直接使用
                return start_time.strftime("%H:%M")
            else:
                # 设置时间在当前时间之前，推迟到明天的对应时间
                adjusted_time = start_time + timedelta(days=1)
                return adjusted_time.strftime("%H:%M")
    else:
        # 其他时间点，直接返回原始时间
        return start_time.strftime("%H:%M")
def handle_reminder_cycle(text, cur_time, extra_time_str):
    cur_date = datetime.fromtimestamp(cur_time)
    # time_obj = datetime.strptime(cur_date, "%Y-%m-%d %H:%M:%S")
    hour = cur_date.hour
    minute = cur_date.minute
    if extra_time_str:
        time_obj = datetime.strptime(extra_time_str, "%H:%M")
    else:
        raise ValueError("Invalid time format or extra_time_str is None")
    ex_hour = time_obj.hour
    ex_minute = time_obj.minute
    if hour < ex_hour or (hour == ex_hour and minute <= ex_minute):
                # 设置时间在当前时间之后，直接使用
        cur_date = cur_date.replace(hour=0, minute=0, second=0, microsecond=0)
        if "今天" in text:
            start_date = cur_date.strftime("%Y-%m-%d %H:%M:%S")
            end_date = start_date
        elif "明天" in text:
            start_date = (cur_date + timedelta(days=1)).strftime("%Y-%m-%d %H:%M:%S")
            end_date = start_date
        elif "后天" in text:
            start_date = (cur_date + timedelta(days=2)).strftime("%Y-%m-%d %H:%M:%S")
            end_date = start_date
        elif "这两天" in text or "这几天" in text:
            start_date = cur_date.strftime("%Y-%m-%d %H:%M:%S")
            end_date = (cur_date + timedelta(days=2)).strftime("%Y-%m-%d %H:%M:%S")
        elif "这周" in text:
            start_date = cur_date.strftime("%Y-%m-%d %H:%M:%S")
            end_date = (cur_date + timedelta(days=6)).strftime("%Y-%m-%d %H:%M:%S")
        elif "这两周" in text:
            start_date = cur_date.strftime("%Y-%m-%d %H:%M:%S")
            end_date = (cur_date + timedelta(days=13)).strftime("%Y-%m-%d %H:%M:%S")
        elif "这个月" in text:
            start_date = cur_date.strftime("%Y-%m-%d %H:%M:%S")
            end_date = (cur_date + timedelta(days=29)).strftime("%Y-%m-%d %H:%M:%S")
        else:
            start_date = cur_date.strftime("%Y-%m-%d %H:%M:%S")
            end_date = (cur_date + timedelta(days=6)).strftime("%Y-%m-%d %H:%M:%S")
            print('zhijie',start_date,end_date)
    else:
        # 设置时间在当前时间之前，推迟到明天的对应时间
        cur_date = cur_date.replace(hour=0, minute=0, second=0, microsecond=0)
        # cur_date = cur_date + timedelta(days=1)
        if "今天" in text:
            start_date = cur_date.strftime("%Y-%m-%d %H:%M:%S")
            end_date = start_date
        elif "明天" in text:
            start_date = (cur_date + timedelta(days=1)).strftime("%Y-%m-%d %H:%M:%S")
            end_date = start_date
        elif "后天" in text:
            start_date = (cur_date + timedelta(days=2)).strftime("%Y-%m-%d %H:%M:%S")
            end_date = start_date
        elif "这两天" in text or "这几天" in text:
            cur_date = cur_date + timedelta(days=1)
            start_date = cur_date.strftime("%Y-%m-%d %H:%M:%S")
            end_date = (cur_date + timedelta(days=2)).strftime("%Y-%m-%d %H:%M:%S")
        elif "这周" in text:
            cur_date = cur_date + timedelta(days=1)
            start_date = cur_date.strftime("%Y-%m-%d %H:%M:%S")
            end_date = (cur_date + timedelta(days=6)).strftime("%Y-%m-%d %H:%M:%S")
        elif "这两周" in text:
            cur_date = cur_date + timedelta(days=1)
            start_date = cur_date.strftime("%Y-%m-%d %H:%M:%S")
            end_date = (cur_date + timedelta(days=13)).strftime("%Y-%m-%d %H:%M:%S")
        elif "这个月" in text:
            cur_date = cur_date + timedelta(days=1)
            start_date = cur_date.strftime("%Y-%m-%d %H:%M:%S")
            end_date = (cur_date + timedelta(days=29)).strftime("%Y-%m-%d %H:%M:%S")
        else:
            cur_date = cur_date + timedelta(days=1)
            start_date = cur_date.strftime("%Y-%m-%d %H:%M:%S")
            end_date = (cur_date + timedelta(days=6)).strftime("%Y-%m-%d %H:%M:%S")
        # start_date_1 = start_date + timedelta(days=1)
        # end_date_1 = end_date + timedelta(days=1)
        # print('st2',start_date_1,end_date_1)
    return start_date, end_date
    
    # cur_date = cur_date.replace(hour=0, minute=0, second=0, microsecond=0)
    # print(cur_date)
    # if "今天" in text:
    #     start_date = cur_date.strftime("%Y-%m-%d %H:%M:%S")
    #     end_date = start_date
    # elif "明天" in text:
    #     start_date = (cur_date + timedelta(days=1)).strftime("%Y-%m-%d %H:%M:%S")
    #     end_date = start_date
    # elif "后天" in text:
    #     start_date = (cur_date + timedelta(days=2)).strftime("%Y-%m-%d %H:%M:%S")
    #     end_date = start_date
    # elif "这两天" in text or "这几天" in text:
    #     start_date = cur_date.strftime("%Y-%m-%d %H:%M:%S")
    #     end_date = (cur_date + timedelta(days=2)).strftime("%Y-%m-%d %H:%M:%S")
    # elif "这周" in text:
    #     start_date = cur_date.strftime("%Y-%m-%d %H:%M:%S")
    #     end_date = (cur_date + timedelta(days=6)).strftime("%Y-%m-%d %H:%M:%S")
    # elif "这两周" in text:
    #     start_date = cur_date.strftime("%Y-%m-%d %H:%M:%S")
    #     end_date = (cur_date + timedelta(days=13)).strftime("%Y-%m-%d %H:%M:%S")
    # elif "这个月" in text:
    #     start_date = cur_date.strftime("%Y-%m-%d %H:%M:%S")
    #     end_date = (cur_date + timedelta(days=29)).strftime("%Y-%m-%d %H:%M:%S")
    # else:
    #     start_date = cur_date.strftime("%Y-%m-%d %H:%M:%S")
    #     end_date = (cur_date + timedelta(days=6)).strftime("%Y-%m-%d %H:%M:%S")

    # return start_date, end_date

def handle_fallback_time_and_cycle(text, cur_time):
    fallback_time = (datetime.fromtimestamp(cur_time) + timedelta(hours=1)).strftime("%H:%M")
    cur_date = datetime.fromtimestamp(cur_time)
    fallback_start_date = cur_date.strftime("%Y-%m-%d")
    fallback_end_date = (cur_date + timedelta(days=6)).strftime("%Y-%m-%d")
    return fallback_time, fallback_start_date, fallback_end_date

print(process_remind_medicine('提醒我上午八点吃药'))
print(process_remind_medicine('明天下午两点提醒我吃药'))
# prinprint(process_remind_medicine('记得提醒我睡前吃药'))t(process_remind_medicine('记得提醒我早上八点吃药'))
print(process_remind_medicine('这两天晚上提醒我吃白加黑'))
print(process_remind_medicine('我每天下午九点得吃胃舒平，记得提醒我一下'))
# print(process_remind_medicine('我下午四点得吃胃舒平，记得提醒我一下'))


