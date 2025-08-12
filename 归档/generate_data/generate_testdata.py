import os
import json



# 综合
prompt0 ='''你现在是一个智能机器人, 同时具备一些功能, 用户与你进行语音交互, 请根据用户对话确认用户意图属于下列哪项:\n
B:用户希望指挥机器人行走移动, 
D:用户希望进行APP操作与控制, 包括对APP页面上的各种操作, 
E:用户希望收听新闻播报, 
G:用户希望播放指定音乐或某一风格类型的音乐, 
H:用户希望观看一段视频或者某部电影等, 
I:用户希望进行家居控制, 
M:用户明确表达自己累了需要去休息或睡觉,  
R:用户希望呼叫管家、家庭助理、家庭助手, 
U:用户希望延迟处理某项任务, 
V:用户希望退出或者终止某项任务, 
Y:用户要求机器人调整语速, 包括加快或降低语速, 
0:用户要求机器人调整音量, 
1:用户呼叫机器人建立一个新的档案, 
A:用户的意图与以上选项都无关\n
请根据用户问题, 给出与问题最相关的选项, 回复选项字母或数字'''
# Y:用户询问健康相关问题
# A:用户希望机器人执行健康检测功能,包括但不限于检测血压、血糖、心率等健康指标
# 1:用户回答'机器人想要确认某事'的问题, 可以理解为机器人想要和用户确认某事, 用户因此作答,
# R:用户问询与旅游相关的问题或希望制定旅游计划
# T:用户希望进行用药管理

# Q2·健康大模型
# prompt4 = "你现在是一个智能机器人, 同时具备一些功能, 用户与你进行语音交互, 请根据机器人与用户对话, 确认意图属于下列哪项:\nA:用户询问用药情况，主要为某个时间段药物吃没吃、药物要吃多少, B:用户希望查询单项健康指标, C:用希望查询整体健康报告, D:用户希望查询单项健康指标的最小或者最低值, E:用户希望查询单项健康指标的最大或者最高值, F:用户希望查询健康指标是否有异常, G:用户希望打开睡眠监测数据或者打开睡眠监测页面或者睡眠报告, H:用户希望了解自己的睡眠状况, I:用户希望询问与睡眠相关的健康问题, Z:用户希望询问与以上不相关的健康问题\n请根据用户回答, 给出与回答最相关的选项, 回复选项字母"

# # 音乐播放
# prompt1 = "你现在是一个智能机器人, 同时具备一些功能, 用户与你进行语音交互, 请根据用户对话确认用户意图属于下列哪项:\nA:播放一首歌曲，包括指定歌名、歌手、风格的歌或者单纯想放一首歌曲, B:播放用户最喜欢的歌曲或者在收藏夹收藏的歌曲, C:播放热歌榜上的歌曲, 或者热度比较高的歌曲, D:播放新歌榜上的歌曲, 或者新出来的歌曲\n请根用户问题, 给出与问题最相关的选项, 回复选项字母"

# # 机器人移动控制
# prompt2 = "你现在是一个智能机器人, 同时具备一些功能, 用户与你进行语音交互, 请根据用户对话确认用户意图属于下列哪项:\nB:用户要求机器人跟随自己, C:用户指挥机器人前往某处或某一地点, D:用户指使机器人调整跟随的距离, 增加或减少距离, E:用户要求机器人停止跟随自己, F:用户要求机器人前往某处或某一地点值守, G:用户遥控机器人移动, 包括前进/后退/左转/右转/后转, H:用户希望机器人来到用户身边, 包括但不限于用户直接说‘过来’等话术\n请根据用户回答, 给出与回答最相关的选项, 回复选项字母"
# # A:用户回答自身在家里所处的某个位置

# # 确认/否认
# prompt3 = "你现在是一个智能机器人, 同时具备一些功能, 用户与你进行语音交互, 请根据机器人与用户对话, 确认意图属于下列哪项:\nA:用户肯定机器人的问询, B:用户否定机器人的问询, D:用户回答与以上意图不相关的其他问题\n请根据用户回答, 给出与回答最相关的选项, 回复选项字母"
# # C:用户推迟机器人的问询/要求, 

# # 睡眠管理
# prompt4 = "你现在是一个智能机器人, 同时具备一些功能, 用户与你进行语音交互, 请根据机器人与用户对话, 确认意图属于下列哪项:\nB:用户询问以周为单位的睡眠报告, C:用户查询睡眠详情报告, D:用户告知机器人自己想安排或需要睡前放松计划, E:用户要求机器人关闭呼吸暂停干预, F:用户和机器人预约睡前放松计划, G:用户希望打开睡眠监测数据或者打开睡眠监测页面或者睡眠报告等界面, H:用户希望了解自己的睡眠状况, I:用户希望询问与睡眠相关的健康问题\n请根据用户回答, 给出与回答最相关的选项, 回复选项字母"
# # A:用户查询单项睡眠指标

# # APP控制
# prompt5 = "你现在是一个智能机器人, 同时具备一些功能, 用户与你进行语音交互, 请根据机器人与用户对话, 确认意图属于下列哪项:\nA:进入登录页面, B:回到主页, C:进入下一页, D:进入前一页, E:切换到最新或最后一个, F:跳过片头片尾, G:取消跳过片头片尾, H:顺序播放, I:循环播放, J:关闭循环播放, K:随机播放, L:关闭随机播放, M:播放下一个, N:播放前一个, O:暂停或停止当前播放, P:恢复当前播放, Q:打开历史记录, R:增加到收藏夹, S:取消收藏, T:打开应用全屏, U:关闭应用全屏, V:返回, W:退出, X:设备休眠, Y:停止或退出检测\n请根据用户回答, 给出与回答最相关的选项, 回复选项字母"

# # 用药管理
# # prompt6 = "你现在是一个智能机器人, 同时具备一些功能, 用户与你进行语音交互, 请根据机器人与用户对话, 确认意图属于下列哪项:\nA:用户询问用药情况，主要为某个时间段药物吃没吃、药物要吃多少, B:用户主动录入药品, D:用户告知药品录入错误或者要求删除用药计划\n请根据用户回答, 给出与回答最相关的选项, 回复选项字母"
# # A->I
# # B->J
# # D->K

# # 非睡眠、用药健康相关
# prompt7 = "你现在是一个智能机器人, 同时具备一些功能, 用户与你进行语音交互, 请根据机器人与用户对话, 确认意图属于下列哪项:\nA:用户希望机器人执行健康检测功能,包括但不限于检测血压、血糖、心率等健康指标, B:用户希望查询单项健康指标, C:用希望查询整体健康报告, D:用户希望查询单项健康指标的最小或者最低值, E:用户希望查询单项健康指标的最大或者最高值, F:用户想确认健康指标是否有异常, G:用户询问(无感)看护报告的相关问题, H:用户主动问诊, 希望联系医生等医护人员, I:用户询问用药情况，主要为某个时间段药物吃没吃、药物要吃多少, J:用户主动录入药品, K:用户告知药品录入错误或者要求删除用药计划, Z:用户希望询问与以上不相关的健康问题\n请根据用户回答, 给出与回答最相关的选项, 回复选项字母"

# # 确认类
# prompt8 = "你现在是一个智能机器人, 同时具备一些功能, 用户与你进行语音交互, 请根据机器人与用户对话, 确认意图属于下列哪项:\nA:机器人问道'王奶奶，请问是您要看医生吗？', 用户以此问题作答, B:机器人问道'您是想现在就进行睡前放松训练吗？', 用户以此问题作答, D:机器人问道'是否删除用药计划？', 用户以此问题作答, E:机器人问道'王奶奶，包含XX种药品，分别为药品1和药品2，请问是您要录入的药品吗？', 用户以此问题作答, F:机器人问道'王奶奶，拍照识别到的药品为XXX，请问是您要录入的药品吗？', 用户以此问题作答, G:机器人问道'王奶奶，我们继续录入下一盒哦，不想录可以说不录了。', 用户以此问题作答, H:机器人问道'王奶奶，接下来从XX日期到XX日期，将为你在XX点、XX点和XX点提供以上药品的用药提醒，请您确认。', 用户以此问题作答, I:机器人问道'王奶奶，真的要狠心放弃小咚为您送上的每日提醒嘛，请尝试尝试吧，也可以告诉小咚，是否出现了录入错误，还是其他原因导致您不想启动的，好吗？', 用户以此问题作答, J:机器人问道'好的，我什么时候再来找你啊？', 用户以此问题作答, K:机器人问道'王奶奶，你是要出门吗？大概几点回来呀？', 用户以此问题作答\n请根据用户回答, 给出与回答最相关的选项, 回复选项字母"
# C:机器人问道'王奶奶，若您想删除错误录入，可念出相应药品名称', 用户以此问题作答, 
prompt1 = "你现在是一个智能机器人, 同时具备一些功能, 用户与你进行语音交互, 请根据用户对话确认用户意图属于下列哪项:\nA:播放一首歌曲，包括指定歌名、歌手、风格的歌或者单纯想放一首歌曲, B:播放用户最喜欢的歌曲或者在收藏夹收藏的歌曲, C:播放热歌榜上的歌曲, 或者热度比较高的歌曲, D:播放新歌榜上的歌曲, 或者新出来的歌曲\n请根用户问题, 给出与问题最相关的选项, 回复选项字母"

# 机器人移动控制
prompt2 = "你现在是一个智能机器人, 同时具备一些功能, 用户与你进行语音交互, 请根据用户对话确认用户意图属于下列哪项:\nB:用户要求机器人跟随自己, C:用户指挥机器人前往某处或某一地点, D:用户指使机器人调整跟随的距离, 增加或减少距离, E:用户要求机器人停止跟随自己, F:用户要求机器人前往某处或某一地点值守, G:用户遥控机器人移动, 包括前进/后退/左转/右转/后转, H:用户希望机器人来到用户身边, 包括但不限于用户直接说‘过来’等话术, I:用户指挥机器人自主充电,J:用户指挥机器人去做智能巡检\n请根据用户回答, 给出与回答最相关的选项, 回复选项字母"
# A:用户回答自身在家里所处的某个位置

# 确认/否认
prompt3 = "你现在是一个智能机器人, 同时具备一些功能, 用户与你进行语音交互, 请根据机器人与用户对话, 确认意图属于下列哪项:\nA:用户肯定机器人的问询, B:用户否定机器人的问询, D:用户回答与以上意图不相关的其他问题\n请根据用户回答, 给出与回答最相关的选项, 回复选项字母"
# C:用户推迟机器人的问询/要求, 

# # 睡眠管理
# prompt4 = "你现在是一个智能机器人, 同时具备一些功能, 用户与你进行语音交互, 请根据机器人与用户对话, 确认意图属于下列哪项:\nB:用户询问过去一段时间的历史睡眠报告, C:用户想要查询过去一段时间更详细的睡眠详情报告, D:用户告知机器人自己想安排或需要睡前放松计划, E:用户要求机器人关闭呼吸暂停干预, F:用户和机器人预约睡前放松计划, I:用户希望询问与睡眠相关的健康问题\n请根据用户回答, 给出与回答最相关的选项, 回复选项字母"
# A:用户查询单项睡眠指标
# H:用户希望了解自己的睡眠状况
# G:用户希望打开睡眠监测数据或者打开睡眠监测页面或者睡眠报告等界面

# APP控制
prompt5 = "你现在是一个智能机器人, 同时具备一些功能, 用户与你进行语音交互, 请根据机器人与用户对话, 确认意图属于下列哪项:\nA:进入登录页面, B:回到主页, C:进入下一页, D:进入前一页, E:切换到最新或最后一个, F:跳过片头片尾, G:取消跳过片头片尾, H:顺序播放, I:循环播放, J:关闭循环播放, K:随机播放, L:关闭随机播放, M:播放下一个, N:播放前一个, O:暂停或停止当前播放, P:恢复当前播放, Q:打开历史记录, R:增加到收藏夹, S:取消收藏, T:打开应用全屏, U:关闭应用全屏, V:返回, W:退出, X:设备休眠, Y:停止或退出检测\n请根据用户回答, 给出与回答最相关的选项, 回复选项字母"


MAX_TRAIN_LEN = 1200
TRAIN_RADIO = 0.9
MAX_APP_CONTROL_LEN = 300

label_map_list = {
    # 'health_detect': ("health_detect.json", "A", prompt0, MAX_TRAIN_LEN, TRAIN_RADIO),  ## Q3
    # 'move_call': ("move_call.json", "B", prompt0, MAX_TRAIN_LEN, TRAIN_RADIO),  ## Q3
    # 'HELP_CALL_DEFAULT': ("emergency.json", "C", prompt0, MAX_TRAIN_LEN, TRAIN_RADIO),  ## Q3·改key
    # 'stop_detect': ("stop_detect.json", "D", prompt0, MAX_TRAIN_LEN, TRAIN_RADIO), 

    # 'APP_CONTROL': ("app_control/app_control.json", "D", prompt0, MAX_TRAIN_LEN * 0.5, TRAIN_RADIO),  ## Q3·改key
    # 'APP_CONTROL_stop': ("stop_detect.json", "D", prompt0, MAX_TRAIN_LEN * 0.5, TRAIN_RADIO),  ## Q3·改key
    
    # 'confirm': ("confirm.json", "E", prompt0, MAX_TRAIN_LEN, TRAIN_RADIO), 
    # 'cancel': ("cancel.json", "F", prompt0, MAX_TRAIN_LEN, TRAIN_RADIO), 

    ## Q3·新闻播放
    'NEWS_PLAY': ("news.json", "E", prompt0, MAX_TRAIN_LEN, TRAIN_RADIO), 

    'music': ("music.json", "G", prompt0, MAX_TRAIN_LEN, TRAIN_RADIO), 
    'VIDEO_PLAY': ("video.json", "H", prompt0, MAX_TRAIN_LEN, TRAIN_RADIO), # 原 MAX_TRAIN_LEN  ## Q3·改key
    'HOME_COMMAND_DEFAULT': ("home_command.json", "I", prompt0, MAX_TRAIN_LEN, TRAIN_RADIO),  ## Q3·改key
    # 'get_weather': ("weather.json", "J", prompt0, MAX_TRAIN_LEN, TRAIN_RADIO),  ## Q3·改key
    # 'FM_AUDIOBOOK_PLAY': ("fm.json", "K", prompt0, MAX_TRAIN_LEN, TRAIN_RADIO), # 原 MAX_TRAIN_LEN  ## Q3·改key
    # 'stop_play': ("stop_play.json", "L", prompt0, MAX_TRAIN_LEN, TRAIN_RADIO), 
    # 'take_care': ("take_care.json", "L", prompt0, MAX_TRAIN_LEN, TRAIN_RADIO), 
    'USER_REST': ("rest.json", "M", prompt0, MAX_TRAIN_LEN, TRAIN_RADIO),  ## Q3·改key
    # 'where': ("where.json", "N", prompt0, MAX_TRAIN_LEN, TRAIN_RADIO),  ## Q3
    # 'stop': ("stop.json", "O", prompt0, MAX_TRAIN_LEN, TRAIN_RADIO), 
    'EMERGENCY_REPORT': ("environment_detect.json", "O", prompt0, MAX_TRAIN_LEN, TRAIN_RADIO),  ## Q3·改key
    # 'CALL_PHONE': ("normal_call.json", "P", prompt0, MAX_TRAIN_LEN, TRAIN_RADIO), 
    # 'CALL_VIDEO_PHONE': ("video_call.json", "Q", prompt0, MAX_TRAIN_LEN, TRAIN_RADIO), 
    'CALL_BUTLER': ("CALL_BUTLER.json", "R", prompt0, MAX_TRAIN_LEN, TRAIN_RADIO),  ## Q3
    # 'travel_plan': ("travel_plan.json", "R", prompt0, MAX_TRAIN_LEN, TRAIN_RADIO),  ## Q3


    ## Q3·新综合
    'DELAY_TASK': ("DELAY_TASK.json", "U", prompt0, MAX_TRAIN_LEN, TRAIN_RADIO), 
    'KILL_CURRENT_TASK': ("KILL_CURRENT_TASK.json", "V", prompt0, MAX_TRAIN_LEN, TRAIN_RADIO), 
    # 'UNCLEAR_MIND': ("UNCLEAR_MIND.json", "W", prompt0, MAX_TRAIN_LEN, TRAIN_RADIO), 
    # 'UNCLEAR_VOICE': ("UNCLEAR_VOICE.json", "X", prompt0, MAX_TRAIN_LEN, TRAIN_RADIO), 
    'VERBAL_SPEED_CHANGE': ("VERBAL_SPEED_CHANGE.json", "Y", prompt0, MAX_TRAIN_LEN, TRAIN_RADIO), 
    # 'ITEM_SEARCHING': ("ITEM_SEARCHING.json", "N", prompt0, MAX_TRAIN_LEN, TRAIN_RADIO), 
    # 'OUT_DOOR_ANNOUNCEMENT': ("OUT_DOOR_ANNOUNCEMENT.json", "T", prompt0, MAX_TRAIN_LEN, TRAIN_RADIO), 
    'VOLUME_CONTROL': ("VOLUME_CONTROL.json", "0", prompt0, MAX_TRAIN_LEN, TRAIN_RADIO), 
    # 'emergency_situation': ("emergency_situation.json", "F", prompt0, MAX_TRAIN_LEN, TRAIN_RADIO), 

    #取物相关的
    # 'ITEM_SEARCHING_1': ("ITEM_SEARCHING.json", "N", prompt0, MAX_TRAIN_LEN, TRAIN_RADIO),
    # 'ITEM_STOP_SEARCHING_1': ("STOP_FINDING.json", "N", prompt0, MAX_TRAIN_LEN, TRAIN_RADIO),

    # 'ITEM_SEARCHING': ("ITEM_SEARCHING.json", "A", prompt8, MAX_TRAIN_LEN, TRAIN_RADIO),
    # 'ITEM_STOP_SEARCHING': ("STOP_FINDING.json", "B", prompt8, MAX_TRAIN_LEN, TRAIN_RADIO),
    'ADD_PROFILE': ("ADD_PROFILE.json", "1", prompt0, MAX_TRAIN_LEN, TRAIN_RADIO),

    
    ## Q3
    # 'medication_ask': ("drug_status.json", "Y", prompt0, 200, TRAIN_RADIO), 
    # 'healthy_indicator_1': ("healthy_indicator.json", "Y", prompt0, 300, TRAIN_RADIO), 
    # 'healthy_report_1': ("healthy_report.json", "Y", prompt0, 300, TRAIN_RADIO), 
    # 'min_health_data_1': ("min_health_data.json", "Y", prompt0, 300, TRAIN_RADIO), 
    # 'max_health_data_1': ("max_health_data.json", "Y", prompt0, 300, TRAIN_RADIO), 
    # 'abnormal_health_data_1': ("abnormal_health_data.json", "Y", prompt0, 300, TRAIN_RADIO), 
    # 'chat_health_1': ("chat_health.json", "Y", prompt0, MAX_TRAIN_LEN, TRAIN_RADIO), # 原8000，后1800
    # 'sleep_data_1': ("sleep_data_new.json", "Y", prompt0, 300, TRAIN_RADIO), 
    # 'sleep_state_1':("sleep_state.json", "Y", prompt0, 300, TRAIN_RADIO),
    # 'sleep_health_chat_1':("sleep_health_chat.json", "Y", prompt0, 300, TRAIN_RADIO),
    
    # 'chat': ("chat_other.json", "Z", prompt0, MAX_TRAIN_LEN, TRAIN_RADIO),  ## Q3·改key
    
    
    # 'chat_other': ("chat_other.json", "A", prompt4, 8000, TRAIN_RADIO), 
    # 'chat_health': ("chat_health.json", "B", prompt4, 8000, TRAIN_RADIO), 
    ## Q3
    # 'medication_ask': ("drug_status.json", "A", prompt4, MAX_TRAIN_LEN, 0.9), 
    # 'healthy_indicator': ("healthy_indicator.json", "B", prompt4, MAX_TRAIN_LEN, TRAIN_RADIO), 
    # 'healthy_report': ("healthy_report.json", "C", prompt4, MAX_TRAIN_LEN, TRAIN_RADIO), 
    # 'min_health_data': ("min_health_data.json", "D", prompt4, MAX_TRAIN_LEN, TRAIN_RADIO), 
    # 'max_health_data': ("max_health_data.json", "E", prompt4, MAX_TRAIN_LEN, TRAIN_RADIO), 
    # 'abnormal_health_data': ("abnormal_health_data.json", "F", prompt4, MAX_TRAIN_LEN, TRAIN_RADIO), 
    # 'sleep_data': ("sleep_data_new.json", "G", prompt4, MAX_TRAIN_LEN, TRAIN_RADIO), 
    # 'sleep_state':("sleep_state.json", "H", prompt4, MAX_TRAIN_LEN, TRAIN_RADIO),
    # 'sleep_health_chat':("sleep_health_chat.json", "I", prompt4, MAX_TRAIN_LEN, TRAIN_RADIO),
    # 'chat_health': ("chat_health.json", "Z", prompt4, MAX_TRAIN_LEN, TRAIN_RADIO), 
    
    
    ## Q3·改key
    'MUSIC_GENERAL_PLAY': ("music_play.json", "A", prompt1, 350, TRAIN_RADIO), # 后添加200
    'MUSIC_FAVORITE_PLAY': ("music_favorite.json", "B", prompt1, 350, TRAIN_RADIO), 
    'MUSIC_HOTBOARD_PLAY': ("music_hotboard.json", "C", prompt1, 350, TRAIN_RADIO), 
    'MUSIC_NEWBOARD_PLAY': ("music_newboard.json", "D", prompt1, 350, TRAIN_RADIO), 
    

    ## Q3 确认/否认/其他
    'CONFIRM_QUESTIONS': ("confirm_cancel_other/CONFIRM_QUESTIONS.json", "A", prompt3, MAX_TRAIN_LEN, TRAIN_RADIO), 
    'DENY_QUESTIONS': ("confirm_cancel_other/DENY_QUESTIONS.json", "B", prompt3, MAX_TRAIN_LEN, TRAIN_RADIO), 
    # 'delay_detect': ("confirm_delay.json", "C", prompt3, MAX_TRAIN_LEN, TRAIN_RADIO), 
    'AVOID_QUESTIONS': ("confirm_cancel_other/AVOID_QUESTIONS.json", "D", prompt3, MAX_TRAIN_LEN, TRAIN_RADIO), 


    ## APP·控制精准版
    'LogIn_1': ('app_control/sub_control/LogIn.json', "D", prompt0, 50, TRAIN_RADIO), 
    'HomePage_1': ('app_control/sub_control/HomePage.json', "D", prompt0, 50, TRAIN_RADIO), 
    'NextPage_1': ('app_control/sub_control/NextPage.json', "D", prompt0, 50, TRAIN_RADIO), 
    'PreviousPage_1': ('app_control/sub_control/PreviousPage.json', "D", prompt0, 50, TRAIN_RADIO), 
    'SWITCH_NEWEST_1': ('app_control/sub_control/SWITCH_NEWEST.json', "D", prompt0, 50, TRAIN_RADIO), 
    'SKIP_OPED_1': ('app_control/sub_control/SKIP_OPED.json', "D", prompt0, 50, TRAIN_RADIO), 
    'UNSKIP_OPED_1': ('app_control/sub_control/UNSKIP_OPED.json', "D", prompt0, 50, TRAIN_RADIO), 
    # 'LIST_LOOP_1': ('app_control/sub_control/LIST_LOOP.json', "D", prompt0, 50, TRAIN_RADIO), 
    'LoopOnIntent_1': ('app_control/sub_control/LoopOnIntent.json', "D", prompt0, 50, TRAIN_RADIO), 
    'LoopOffIntent_1': ('app_control/sub_control/LoopOffIntent.json', "D", prompt0, 50, TRAIN_RADIO), 
    'ShuffleOnIntent_1': ('app_control/sub_control/ShuffleOnIntent.json', "D", prompt0, 50, TRAIN_RADIO), 
    'ShuffleOffIntent_1': ('app_control/sub_control/ShuffleOffIntent.json', "D", prompt0, 50, TRAIN_RADIO), 
    'NextIntent_1': ('app_control/sub_control/NextIntent.json', "D", prompt0, 50, TRAIN_RADIO), 
    'PreviousIntent_1': ('app_control/sub_control/PreviousIntent.json', "D", prompt0, 50, TRAIN_RADIO), 
    'PauseIntent_1': ('app_control/sub_control/PauseIntent.json', "D", prompt0, 50, TRAIN_RADIO), 
    'ResumeIntent_1': ('app_control/sub_control/ResumeIntent.json', "D", prompt0, 50, TRAIN_RADIO), 
    'PlayHistory_1': ('app_control/sub_control/PlayHistory.json', "D", prompt0, 50, TRAIN_RADIO), 
    'favorite_1': ("favorite.json", "D", prompt0, 50, TRAIN_RADIO), 
    'CANCEL_FAVORITE_1': ('app_control/sub_control/CANCEL_FAVORITE.json', "D", prompt0, 50, TRAIN_RADIO), 
    'OPEN_FULL_SCREEN_1': ('app_control/sub_control/OPEN_FULL_SCREEN.json', "D", prompt0, 50, TRAIN_RADIO), 
    'QUIT_FULL_SCREEN_1': ('app_control/sub_control/QUIT_FULL_SCREEN.json', "D", prompt0, 50, TRAIN_RADIO), 
    'RETURN_1': ('app_control/sub_control/RETURN.json', "D", prompt0, 50, TRAIN_RADIO), 
    'EXIT_1': ('app_control/sub_control/EXIT.json', "D", prompt0, 50, TRAIN_RADIO), 
    'SLEEP_1': ('app_control/sub_control/SLEEP.json', "D", prompt0, 50, TRAIN_RADIO), 
    'STOP_1': ("stop_detect.json", "D", prompt0, 50, TRAIN_RADIO), 

    'LogIn': ('app_control/sub_control/LogIn.json', "A", prompt5, MAX_APP_CONTROL_LEN, TRAIN_RADIO), 
    'HomePage': ('app_control/sub_control/HomePage.json', "B", prompt5, MAX_APP_CONTROL_LEN, TRAIN_RADIO), 
    'NextPage': ('app_control/sub_control/NextPage.json', "C", prompt5, MAX_APP_CONTROL_LEN, TRAIN_RADIO), 
    'PreviousPage': ('app_control/sub_control/PreviousPage.json', "D", prompt5, MAX_APP_CONTROL_LEN, TRAIN_RADIO), 
    'SWITCH_NEWEST': ('app_control/sub_control/SWITCH_NEWEST.json', "E", prompt5, MAX_APP_CONTROL_LEN, TRAIN_RADIO), 
    'SKIP_OPED': ('app_control/sub_control/SKIP_OPED.json', "F", prompt5, MAX_APP_CONTROL_LEN, TRAIN_RADIO), 
    'UNSKIP_OPED': ('app_control/sub_control/UNSKIP_OPED.json', "G", prompt5, MAX_APP_CONTROL_LEN, TRAIN_RADIO), 
    # 'LIST_LOOP': ('app_control/sub_control/LIST_LOOP.json', "H", prompt5, MAX_APP_CONTROL_LEN, TRAIN_RADIO), 
    'LoopOnIntent': ('app_control/sub_control/LoopOnIntent.json', "I", prompt5, MAX_APP_CONTROL_LEN, TRAIN_RADIO), 
    'LoopOffIntent': ('app_control/sub_control/LoopOffIntent.json', "J", prompt5, MAX_APP_CONTROL_LEN, TRAIN_RADIO), 
    'ShuffleOnIntent': ('app_control/sub_control/ShuffleOnIntent.json', "K", prompt5, MAX_APP_CONTROL_LEN, TRAIN_RADIO), 
    'ShuffleOffIntent': ('app_control/sub_control/ShuffleOffIntent.json', "L", prompt5, MAX_APP_CONTROL_LEN, TRAIN_RADIO), 
    'NextIntent': ('app_control/sub_control/NextIntent.json', "M", prompt5, MAX_APP_CONTROL_LEN, TRAIN_RADIO), 
    'PreviousIntent': ('app_control/sub_control/PreviousIntent.json', "N", prompt5, MAX_APP_CONTROL_LEN, TRAIN_RADIO), 
    'PauseIntent': ('app_control/sub_control/PauseIntent.json', "O", prompt5, MAX_APP_CONTROL_LEN, TRAIN_RADIO), 
    'ResumeIntent': ('app_control/sub_control/ResumeIntent.json', "P", prompt5, MAX_APP_CONTROL_LEN, TRAIN_RADIO), 
    'PlayHistory': ('app_control/sub_control/PlayHistory.json', "Q", prompt5, MAX_APP_CONTROL_LEN, TRAIN_RADIO), 
    'favorite': ("favorite.json", "R", prompt5, MAX_APP_CONTROL_LEN, TRAIN_RADIO), 
    'CANCEL_FAVORITE': ('app_control/sub_control/CANCEL_FAVORITE.json', "S", prompt5, MAX_APP_CONTROL_LEN, TRAIN_RADIO), 
    'OPEN_FULL_SCREEN': ('app_control/sub_control/OPEN_FULL_SCREEN.json', "T", prompt5, MAX_APP_CONTROL_LEN, TRAIN_RADIO), 
    'QUIT_FULL_SCREEN': ('app_control/sub_control/QUIT_FULL_SCREEN.json', "U", prompt5, MAX_APP_CONTROL_LEN, TRAIN_RADIO), 
    'RETURN': ('app_control/sub_control/RETURN.json', "V", prompt5, MAX_APP_CONTROL_LEN, TRAIN_RADIO), 
    'EXIT': ('app_control/sub_control/EXIT.json', "W", prompt5, MAX_APP_CONTROL_LEN, TRAIN_RADIO), 
    'SLEEP': ('app_control/sub_control/SLEEP.json', "X", prompt5, MAX_APP_CONTROL_LEN, TRAIN_RADIO), 
    'STOP': ("stop_detect.json", "Y", prompt5, MAX_APP_CONTROL_LEN + 100, TRAIN_RADIO), 

    

    ## Q3·机器人移动控制
    'MOVE_CALL_1': ("move_call.json", "B", prompt0, 172, TRAIN_RADIO), 
    # 'WHERE_IS_USER_1': ("where.json", "B", prompt0, 150, TRAIN_RADIO), 
    'MOVE_FOLLOW_ME_1': ("move_control/Move_Follow_Me.json", "B", prompt0, 172, TRAIN_RADIO), 
    'MOVE_TO_POINT_1': ("move_control/Move_To_Point.json", "B", prompt0, 172, TRAIN_RADIO), 
    'MOVE_ADJUST_FOLLOW_1': ("move_control/Move_Adjust_Follow.json", "B", prompt0, 172, TRAIN_RADIO), 
    'MOVE_STOP_FOLLOW_1': ("move_control/Move_Stop_Follow.json", "B", prompt0, 172, TRAIN_RADIO), 
    'MOVE_GUARD_POINT_1': ("move_control/Move_Guard_Point.json", "B", prompt0, 172, TRAIN_RADIO), 
    'MOVE_REMOTE_CONTROL_1': ("move_control/Move_Remote_Control.json", "B", prompt0, 172, TRAIN_RADIO), 
    'MOVE_INSPECTION_1': ("move_control/INSPECTION.json", "B", prompt0, 172, TRAIN_RADIO), 
    'MOVE_CHARGE_1': ("move_control/Move_Remote_Control.json", "B", prompt0, 172, TRAIN_RADIO), 

    'MOVE_CALL': ("move_call.json", "H", prompt2, 600, TRAIN_RADIO), 
    # 'WHERE_IS_USER': ("where.json", "A", prompt2, 600, TRAIN_RADIO), 
    'MOVE_FOLLOW_ME': ("move_control/Move_Follow_Me.json", "B", prompt2, 600, TRAIN_RADIO), 
    'MOVE_TO_POINT': ("move_control/Move_To_Point.json", "C", prompt2, 600, TRAIN_RADIO), 
    'MOVE_ADJUST_FOLLOW': ("move_control/Move_Adjust_Follow.json", "D", prompt2, 600, TRAIN_RADIO), 
    'MOVE_STOP_FOLLOW': ("move_control/Move_Stop_Follow.json", "E", prompt2, 600, TRAIN_RADIO), 
    'MOVE_GUARD_POINT': ("move_control/Move_Guard_Point.json", "F", prompt2, 600, TRAIN_RADIO), 
    'MOVE_REMOTE_CONTROL': ("move_control/Move_Remote_Control.json", "G", prompt2, 600, TRAIN_RADIO),
    'MOVE_INSPECTION': ("move_control/INSPECTION.json", "I", prompt2, 600, TRAIN_RADIO),
    'MOVE_CHARGE': ("move_control/Move_Remote_Control.json", "J", prompt2, 600, TRAIN_RADIO),



    ## Q3·睡眠管理
    # 'OPEN_SLEEP_DATA_1': ("sleep_data_new.json", "S", prompt0, 171, TRAIN_RADIO),
    # 'sleep_state_1':("sleep_state.json", "S", prompt0, 150, TRAIN_RADIO),
    # 'sleep_health_chat_1':("sleep_health_chat.json", "S", prompt0, 200, TRAIN_RADIO),
    # # 'Sleep_Indicator_1': ("sleep_management/Sleep_Indicator.json", "S", prompt0, 150, TRAIN_RADIO), 
    # 'QUERY_SLEEP_REPORT_1': ("sleep_management/Weekly_Sleep_Report.json", "S", prompt0, 200, TRAIN_RADIO), 
    # 'DETAILED_SLEEP_REPORT_1': ("sleep_management/Detailed_Sleep_Report.json", "S", prompt0, 200, TRAIN_RADIO), 
    # 'BEDTIME_FITNESS_PLAN_1': ("sleep_management/BEDTIME_FITNESS_PLAN.json", "S", prompt0, 200, TRAIN_RADIO), 
    # 'PLANNING_BEDTIME_FITNESS_PLAN_1': ("sleep_management/PLANNING_BEDTIME_FITNESS_PLAN.json", "S", prompt0, 200, TRAIN_RADIO), 
    # 'STOP_APNEA_INTERVENTION_1': ("sleep_management/STOP_APNEA_INTERVENTION.json", "S", prompt0, 200, TRAIN_RADIO), 


    # 'OPEN_SLEEP_DATA': ("sleep_data_new.json", "G", prompt4, MAX_TRAIN_LEN, TRAIN_RADIO),  ## Q3·改key
    # 'sleep_state':("sleep_state.json", "H", prompt4, MAX_TRAIN_LEN, TRAIN_RADIO),
    # 'sleep_health_chat':("sleep_health_chat.json", "I", prompt4, MAX_TRAIN_LEN, TRAIN_RADIO),
    # # 'Sleep_Indicator': ("sleep_management/Sleep_Indicator.json", "A", prompt4, MAX_TRAIN_LEN, TRAIN_RADIO), 
    # 'QUERY_SLEEP_REPORT': ("sleep_management/Weekly_Sleep_Report.json", "B", prompt4, 800, TRAIN_RADIO), 
    # 'DETAILED_SLEEP_REPORT': ("sleep_management/Detailed_Sleep_Report.json", "C", prompt4, MAX_TRAIN_LEN, TRAIN_RADIO), 
    # 'BEDTIME_FITNESS_PLAN': ("sleep_management/BEDTIME_FITNESS_PLAN.json", "D", prompt4, MAX_TRAIN_LEN, TRAIN_RADIO), 
    # 'PLANNING_BEDTIME_FITNESS_PLAN': ("sleep_management/PLANNING_BEDTIME_FITNESS_PLAN.json", "F", prompt4, MAX_TRAIN_LEN, TRAIN_RADIO),
    # 'STOP_APNEA_INTERVENTION': ("sleep_management/STOP_APNEA_INTERVENTION.json", "E", prompt4, MAX_TRAIN_LEN, TRAIN_RADIO),  


    ## Q3·用药管理
    # 'ASK_MEDICATION_1': ("drug_status.json", "S", prompt0, 300, TRAIN_RADIO), 
    # 'ACTIVE_MEDICINE_RECORD_1':("drug_management/ACTIVE_MEDICINE_RECORD.json", "S", prompt0, 300, TRAIN_RADIO),
    # 'DELETE_MEDICINE_PLAN_1':("drug_management/DELETE_MEDICINE_PLAN.json", "S", prompt0, 300, TRAIN_RADIO),

    # 'ASK_MEDICATION': ("drug_status.json", "A", prompt6, MAX_TRAIN_LEN, 0.9), 
    # 'ACTIVE_MEDICINE_RECORD':("drug_management/ACTIVE_MEDICINE_RECORD.json", "B", prompt6, MAX_TRAIN_LEN, TRAIN_RADIO),
    # 'DELETE_MEDICINE_PLAN':("drug_management/DELETE_MEDICINE_PLAN.json", "D", prompt6, MAX_TRAIN_LEN, TRAIN_RADIO),


    # ## Q3·非睡眠，用药健康相关
    # 'HEALTH_DETECTION_DEFAULT_1': ("Health_Test.json", "A", prompt0, 100, TRAIN_RADIO),  # health_detect.json
    # 'EX_DEVICE_DETECTION_1': ("External_Test.json", "A", prompt0, 95, TRAIN_RADIO),  # 无
    # 'healthy_indicator_1': ("Single_Healthy_Indicator_Query.json", "A", prompt0, 100, TRAIN_RADIO),  # healthy_indicator.json
    # # 'healthy_indicator_1': ("sleep_management/Sleep_Indicator.json", "A", prompt0, 30, TRAIN_RADIO), 
    # 'healthy_report_1': ("healthy_report.json", "A", prompt0, 100, TRAIN_RADIO), 
    # 'MAX_HEALTH_DATA_1': ("max_health_data.json", "A", prompt0, 100, TRAIN_RADIO), 
    # 'MIN_HEALTH_DATA_1': ("min_health_data.json", "A", prompt0, 100, TRAIN_RADIO), 
    # 'ABNORMAL_HEALTH_DATA_1': ("abnormal_health_data.json", "A", prompt0, 100, TRAIN_RADIO),
    # 'health_chat_1': ("chat_health.json", "A", prompt0, 100 + 50, TRAIN_RADIO), 
    # 'NON_CONTACT_CHECKREPORT_QUERY_1': ("health_related/NON_CONTACT_CHECKREPORT_QUERY.json", "A", prompt0, 100, TRAIN_RADIO), 
    # 'MEDICAL_CONSULTATION_1': ("health_related/MEDICAL_CONSULTATION.json", "A", prompt0, 100, TRAIN_RADIO), 
    # 'ASK_MEDICATION_1': ("drug_status.json", "A", prompt0, 100, TRAIN_RADIO), 
    # 'ACTIVE_MEDICINE_RECORD_1':("drug_management/ACTIVE_MEDICINE_RECORD.json", "A", prompt0, 100, TRAIN_RADIO),
    # 'DELETE_MEDICINE_PLAN_1':("drug_management/DELETE_MEDICINE_PLAN.json", "A", prompt0, 100, TRAIN_RADIO),
    # 'drug_status_joint_1':("drug_status_joint.json", "A", prompt0, 100, TRAIN_RADIO),
    # 'GET_MEDCINE_1':("GET_MEDICINE.json", "A", prompt0, 100, TRAIN_RADIO),

    # 'HEALTH_DETECTION_DEFAULT': ("Health_Test.json", "A", prompt7, 500, TRAIN_RADIO),  # health_detect.json
    # 'EX_DEVICE_DETECTION': ("External_Test.json", "L", prompt7, 500, TRAIN_RADIO),  # 无
    # 'healthy_indicator': ("Single_Healthy_Indicator_Query.json", "B", prompt7, 500, TRAIN_RADIO),  # healthy_indicator.json
    # # 'healthy_indicator': ("sleep_management/Sleep_Indicator.json", "B", prompt7, 150, TRAIN_RADIO),
    # 'healthy_report': ("healthy_report.json", "C", prompt7, 500, TRAIN_RADIO), 
    # 'MAX_HEALTH_DATA': ("max_health_data.json", "E", prompt7, 500, TRAIN_RADIO), 
    # 'MIN_HEALTH_DATA': ("min_health_data.json", "D", prompt7, 500, TRAIN_RADIO), 
    # 'ABNORMAL_HEALTH_DATA': ("abnormal_health_data.json", "F", prompt7, 500, TRAIN_RADIO),
    # 'health_chat': ("chat_health.json", "Z", prompt7, 500 + 100, TRAIN_RADIO), 
    # 'NON_CONTACT_CHECKREPORT_QUERY': ("health_related/NON_CONTACT_CHECKREPORT_QUERY.json", "G", prompt7, 500, TRAIN_RADIO), 
    # 'MEDICAL_CONSULTATION': ("health_related/MEDICAL_CONSULTATION.json", "H", prompt7, 500, TRAIN_RADIO), 
    # 'ASK_MEDICATION': ("drug_status.json", "I", prompt7, 500, TRAIN_RADIO),
    # 'drug_status_joint':("drug_status_joint.json", "M", prompt7, 500, TRAIN_RADIO), 
    # 'ACTIVE_MEDICINE_RECORD':("drug_management/ACTIVE_MEDICINE_RECORD.json", "J", prompt7, 500, TRAIN_RADIO),
    # 'DELETE_MEDICINE_PLAN':("drug_management/DELETE_MEDICINE_PLAN.json", "K", prompt7, 500, TRAIN_RADIO),
    # 'GET_MEDCINE':("GET_MEDICINE.json", "0", prompt7, 500, TRAIN_RADIO),

    ## Q3·确认类
    # 'CONFIRM_CONSULTATION_PERSON_1': ("confirmation/CONFIRM_CONSULTATION_PERSON.json", "1", prompt0, 300, TRAIN_RADIO), 
    # 'CONFIRM_BEDTIME_FITNESS_PLAN_1': ("confirmation/CONFIRM_BEDTIME_FITNESS_PLAN.json", "1", prompt0, 300, TRAIN_RADIO), 
    # 'CONFIRM_DELETE_MEDICINE_PLAN_1': ("confirmation/CONFIRM_DELETE_MEDICINE_PLAN.json", "1", prompt0, 300, TRAIN_RADIO), 
    # 'CONFIRM_PRESCRIPTION_PHOTO_1': ("confirmation/CONFIRM_PRESCRIPTION_PHOTO.json", "1", prompt0, 300, TRAIN_RADIO), 
    # 'CONFIRM_MEDICINE_NAME_PHOTO_1': ("confirmation/CONFIRM_MEDICINE_NAME_PHOTO.json", "1", prompt0, 300, TRAIN_RADIO), 
    # 'CONFIRM_MEDICINE_RECORD_PHOTO_1': ("confirmation/CONFIRM_MEDICINE_RECORD_PHOTO.json", "1", prompt0, 300, TRAIN_RADIO), 
    # 'ANNOUNCE_MEDICINE_PHOTO_1': ("confirmation/ANNOUNCE_MEDICINE_PHOTO.json", "1", prompt0, 300, TRAIN_RADIO), 
    # 'CANCEL_ANNOUNCE_MEDICINE_PHOTO_1': ("confirmation/CANCEL_ANNOUNCE_MEDICINE_PHOTO.json", "1", prompt0, 300, TRAIN_RADIO), 
    # 'DELAY_CONFIRM_TIME_1': ("confirmation/DELAY_CONFIRM_TIME.json", "1", prompt0, 300, TRAIN_RADIO), 
    # 'ASK_OUTSIDE_1': ("confirmation/ASK_OUTSIDE.json", "1", prompt0, 300, TRAIN_RADIO), 
    
    # 'CONFIRM_CONSULTATION_PERSON': ("confirmation/CONFIRM_CONSULTATION_PERSON.json", "A", prompt8, MAX_TRAIN_LEN, TRAIN_RADIO), 
    # 'CONFIRM_BEDTIME_FITNESS_PLAN': ("confirmation/CONFIRM_BEDTIME_FITNESS_PLAN.json", "B", prompt8, MAX_TRAIN_LEN, TRAIN_RADIO), 
    # 'CONFIRM_DELETE_MEDICINE_PLAN': ("confirmation/CONFIRM_DELETE_MEDICINE_PLAN.json", "D", prompt8, MAX_TRAIN_LEN, TRAIN_RADIO), 
    # 'CONFIRM_PRESCRIPTION_PHOTO': ("confirmation/CONFIRM_PRESCRIPTION_PHOTO.json", "E", prompt8, MAX_TRAIN_LEN, TRAIN_RADIO), 
    # 'CONFIRM_MEDICINE_NAME_PHOTO': ("confirmation/CONFIRM_MEDICINE_NAME_PHOTO.json", "F", prompt8, MAX_TRAIN_LEN, TRAIN_RADIO), 
    # 'CONFIRM_MEDICINE_RECORD_PHOTO': ("confirmation/CONFIRM_MEDICINE_RECORD_PHOTO.json", "G", prompt8, MAX_TRAIN_LEN, TRAIN_RADIO), 
    # 'ANNOUNCE_MEDICINE_PHOTO': ("confirmation/ANNOUNCE_MEDICINE_PHOTO.json", "H", prompt8, MAX_TRAIN_LEN, TRAIN_RADIO), 
    # 'CANCEL_ANNOUNCE_MEDICINE_PHOTO': ("confirmation/CANCEL_ANNOUNCE_MEDICINE_PHOTO.json", "I", prompt8, MAX_TRAIN_LEN, TRAIN_RADIO), 
    # 'DELAY_CONFIRM_TIME': ("confirmation/DELAY_CONFIRM_TIME.json", "G", prompt8, MAX_TRAIN_LEN, TRAIN_RADIO), 
    # 'ASK_OUTSIDE': ("confirmation/ASK_OUTSIDE.json", "K", prompt8, MAX_TRAIN_LEN, TRAIN_RADIO), 

}


folder_path = 'test_data/'
result_list = []

for filename in os.listdir(folder_path):
    file_base_name = os.path.splitext(filename)[0]

    file_keys = [file_base_name, f"{file_base_name}_1"]
    # print(file_keys)

    for file_key in file_keys:
        if file_key in label_map_list:
            file_path = os.path.join(folder_path, filename)
            with open(file_path, 'r', encoding='utf-8') as file:
                lines = file.readlines()

            _, output, instruction, _, _ = label_map_list[file_key]

            for line in lines:
                result_dict = {
                    "instruction": instruction,
                    "input": f"用户:{line.strip()}",
                    "output": output
                }
                result_list.append(result_dict)



output_json_path = 'test_data_with_1st_intent_3.0.json'
with open(output_json_path, 'w', encoding='utf-8') as outfile:
    json.dump(result_list, outfile, ensure_ascii=False, indent=4)

print(f"文件已成功保存到 {output_json_path}")