#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import pandas as pd
import sys

"""
for mm in `seq 438 496`;do ./plot.py $mm 0 ; done
"""
_metric_number, _subplots = sys.argv[1:3]
print(f'{_metric_number} {_subplots}')
#plt.figure(figsize=(10, 5))
prefix = '/Users/piccinal/git/CSCS/DWDI/dwdi.git/emoi/query_ES/sma/jid27625/csv'
outfix = '/tmp/0/plot/png/jid27625'
if _subplots == '0':
    # print('A')
    for gg in range(4):
        in_csv = f'{prefix}/metric{_metric_number}-gpu{gg}.csv'
        df = pd.read_csv(in_csv)
        # print(df)
        timestamps = pd.to_datetime(df['ts']).to_list()
        values = df['value'].to_list()
        plt.plot(timestamps, values, marker='x', markersize=.5, linestyle='-', label=in_csv.split('/')[-1])  # '-'

    # plt.gca().xaxis.set_major_formatter(mdates.DateFormatter('%Y-%m-%d %H:%M:%S'))
    plt.gca().xaxis.set_major_formatter(mdates.DateFormatter('%H:%M:%S'))
    plt.gca().xaxis.set_major_locator(mdates.AutoDateLocator())
    plt.xticks(rotation=45)

    # Add labels and title
    #plt.xlabel('Timestamp')
    #plt.ylabel('Value')
    plt.legend()
    #plt.title('metric name')
    plt.tight_layout()
    plt.grid(True)
    # plt.show()
    plt.savefig(f'{outfix}/{_metric_number}_{_subplots}.png')

else:
    # print('B')
    figure, axis = plt.subplots(2, 2)
    plt.tight_layout()
    plt.grid(True)

    # gpu:0
    in_csv = f'{prefix}/metric{_metric_number}-gpu0.csv'
    df = pd.read_csv(in_csv)
    timestamps = pd.to_datetime(df['ts']).to_list()
    values = df['value'].to_list()
    axis[0, 0].plot(timestamps, values, marker='x', markersize=.5, linestyle='-', label=in_csv.split('/')[-1], color='r')

    # gpu:1
    in_csv = f'{prefix}/metric{_metric_number}-gpu1.csv'
    df = pd.read_csv(in_csv)
    timestamps = pd.to_datetime(df['ts']).to_list()
    values = df['value'].to_list()
    axis[0, 1].plot(timestamps, values, marker='x', markersize=.5, linestyle=' ', label=in_csv.split('/')[-1], color='g')

    # gpu:2
    in_csv = f'{prefix}/metric{_metric_number}-gpu2.csv'
    df = pd.read_csv(in_csv)
    timestamps = pd.to_datetime(df['ts']).to_list()
    values = df['value'].to_list()
    axis[1, 0].plot(timestamps, values, marker='x', markersize=.5, linestyle=' ', label=in_csv.split('/')[-1], color='b')

    # gpu:3
    in_csv = f'{prefix}/metric{_metric_number}-gpu3.csv'
    df = pd.read_csv(in_csv)
    timestamps = pd.to_datetime(df['ts']).to_list()
    values = df['value'].to_list()
    axis[1, 1].plot(timestamps, values, marker='x', markersize=.5, linestyle='-', label=in_csv.split('/')[-1], color='y')

    #plt.gca().xaxis.set_major_formatter(mdates.DateFormatter('%H:%M:%S'))
    #plt.gca().xaxis.set_major_locator(mdates.AutoDateLocator())
    #plt.xticks(rotation=45)
    # plt.plot(timestamps, values, marker='x', markersize=.5, linestyle='-', label=in_csv.split('/')[-1])  # '-'
    # plt.gca().xaxis.set_major_formatter(mdates.DateFormatter('%Y-%m-%d %H:%M:%S'))
    # axis[0, 0].gca().xaxis.set_major_formatter(mdates.DateFormatter('%H:%M:%S'))
    # axis[0, 0].gca().xaxis.set_major_locator(mdates.AutoDateLocator())
    # axis[0, 0].set_title("Sine Function")
    # plt.xticks(rotation=45)
    # plt.tight_layout()
    # plt.grid(True)
    plt.legend()
    plt.savefig(f'{outfix}/{_metric_number}_{_subplots}.png')

#     for gg in range(4):
#         in_csv = f'/Users/piccinal/git/CSCS/DWDI/dwdi.git/emoi/query_ES/sma/metric{_metric_number}-gpu{gg}.csv'
#         df = pd.read_csv(in_csv)
#         # print(df)
#         timestamps = pd.to_datetime(df['ts']).to_list()
#         values = df['value'].to_list()
#         plt.plot(timestamps, values, marker='x', markersize=.5, linestyle='-', label=in_csv.split('/')[-1])  # '-'
#         # plt.gca().xaxis.set_major_formatter(mdates.DateFormatter('%Y-%m-%d %H:%M:%S'))
#         plt.gca().xaxis.set_major_formatter(mdates.DateFormatter('%H:%M:%S'))
#         plt.gca().xaxis.set_major_locator(mdates.AutoDateLocator())
#         plt.xticks(rotation=45)
#         # Add labels and title
#         #plt.xlabel('Timestamp')
#         #plt.ylabel('Value')
#         plt.legend()
#         #plt.title('metric name')
#         plt.tight_layout()
#         plt.grid(True)
#         # plt.show()
#         plt.savefig(f'/tmp/0/plot/png/{_metric_number}_{gg}.png')
