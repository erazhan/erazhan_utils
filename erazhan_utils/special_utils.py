# -*- coding = utf-8 -*-
# @time: 2022/2/23 3:01 下午
# @Author: erazhan
# @File: special_utils.py

# ----------------------------------------------------------------------------------------------------------------------
# 本文件设置一些其它的一些特殊通用
import os
import time
from datetime import datetime
import re
import traceback
import socket
from .time_utils import trans_str2struct,trans_struct2timestamp

def get_expire_date(N = 1, mode = "static", hour = 1):

    '''
    :param N: default = 1, N = 1, 接下去的第N天
    :param mode: defalut = "static": 固定在第N天的凌晨1点, "dynamic": 在当前时刻(精确到秒)后第N天的同一时刻
    :return:
    '''

    TN = time.localtime(time.time() + 86400 * N)

    # next_day
    year = TN.tm_year
    month = TN.tm_mon
    day = TN.tm_mday

    if mode == "static":
        # 设置为凌晨1点
        hour = hour
        minute = 0
        second = 0
    elif mode == "dynamic":
        # 第N天的同一时刻
        hour = TN.tm_hour
        minute = TN.tm_min
        second = TN.tm_sec
    else:
        raise ValueError("mode error: %s"%mode)

    dt = datetime(year, month, day, hour, minute, second)

    return dt

def remove_emoji(record):

    # content = "BGM好好听[失望][失望][失望][皱眉][皱眉]"

    # content = "chat:[破涕為笑]以前有过 chat:[微笑][握手] chat:[微笑][握手][握手] chat:[强]您的健康意识还是不错的"
    pattern = re.compile(r'\[.\]|\[..\]|\[...\]|\[....\]|\[.....\]|\[......\]')

    # emojis = pattern.findall(record) # 抽取表情包
    try:
        text = pattern.sub("", record) # 去除表情包
    except:
        text = record

    if len(text):
        return text
    else:
        return "空"

def remove_quote(record):

    record = "".join(record.strip().split())
    # quote = "- - - - - - - - - - - - - - -"
    quote = "---------------"
    if quote not in record:
        return record
    try:
        new_record = record.split(quote)[-1]
    except:
        new_record = record

    if len(new_record):
        return new_record
    else:
        return "空"

def trans_singleQM2doubleQM(text):
    '''将文本中的单引号转为双引号，便于后续使用json.loads
    QM: quotation marks
    '''
    try:
        text = re.sub('\'', '\"', text)
    except:
        pass

    return text

def sort_dict(raw_dict, sort_index = 1, reverse = True):

    new_dict = dict(sorted(list(raw_dict.items()),key = lambda x:x[sort_index],reverse= reverse))

    return new_dict

def padding_zero(num, digit=0):

    assert type(num)==int and num>=0
    str_num = str(num)
    if digit < len(str_num):
        digit = len(str_num)
    if len(str_num)<digit:
        str_num = "0" * (digit-len(str_num)) + str_num

    return str_num

def drop_same_words(old_list):
    """去除重复元素，并且保持原来的顺序"""
    new_list = []

    for one_kw in old_list:
        one_kw = one_kw.strip()

        if one_kw not in new_list:
            new_list.append(one_kw)

    return new_list

def split_text_by_puncation(text, punctuation = "。，,?？!！；：;:"):
    """按标点符号拆分句子"""
    try:
        split_pre_texts = re.split(r"[%s]"%punctuation,text)
    except:
        split_pre_texts = [text]

    return split_pre_texts

def print_call_stack(print_edge=False):
    """
    追踪上游位置的代码，
    用法：在固定位置P导入本函数，在主函数执行命令后，观察是否执行P位置的代码，如果执行，则可以观察到主函数到P位置的执行路径
    """
    stack = traceback.format_stack()
    if print_edge:
        print("-"*100)
    print("print_call_stack")
    for line in stack:
        print(line.strip())
        # print("-" * 100)
    if print_edge:
        print("-"*100)

def sort_filename_by_date(file_dir,suffix=".json",except_day=None,reverse=True):
    """对按日期结尾的数据进行排序
    file_dir: 文件夹名称，注意文件夹中的格式必须一致
    suffix: 文件名后缀，必须一致，比如.json, .csv, .xlsx等
    expect_day: 除去的日期，如果命中的日期和expect_day, 则跳过该日期
    reverse: 是否按日期倒序排序，默认为True
    比如: 文件夹中有test_20251126.json, test_20251127.json
    最终返回{"test_20251127.json": 20251127的时间戳, "test_20251126.json": 20251126的时间戳}
    详细使用见get_latest_filename函数
    """
    file_list = [e for e in os.listdir(file_dir) if e.endswith(suffix)]

    day_file_dict = {}
    for one_file in file_list:
        one_day = one_file.split(suffix)[0].split("_")[-1]
        if except_day==one_day:
            continue
        try:
            # 过滤掉需要删除的数据
            day_file_dict[one_file] = trans_struct2timestamp(trans_str2struct(one_day, date_format="%Y%m%d"))
        except Exception as e:
            day_file_dict[one_file] = -1 # 用于后续过滤掉小于某日期的所有数据
            print(f"sort filename {one_file} error: {e}")

    day_file_dict = sort_dict(day_file_dict,reverse=reverse)
    return day_file_dict

def get_latest_filename(file_dir, suffix=".json",except_day=None,reverse=True):
    """
    获得文件夹中最新日期的数据文件，参数说明同sort_filename_by_date
    """
    day_file_dict = sort_filename_by_date(file_dir,suffix=suffix,except_day=except_day,reverse=reverse)
    if except_day is not None:
        except_timestamp = trans_struct2timestamp(trans_str2struct(except_day,date_format="%Y%m%d"))
        day_file_dict = {k:v for k,v in day_file_dict.items() if v<except_timestamp}
    latest_filename = os.path.join(file_dir,list(day_file_dict.keys())[0])

    return latest_filename

def get_ip_address():
    """获取电脑的IP地址，windows和linux均有效"""
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.connect(("8.8.8.8", 80))
    # rere = s.getsockname()
    # print("rere",rere)
    ip_address = s.getsockname()[0]
    s.close()
    return ip_address

if __name__ == "__main__":

    text = "霓虹，测试;标点,符号。"
    result = split_text_by_puncation(text)
    print(result)
