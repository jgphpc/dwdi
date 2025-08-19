import requests
import pandas as pd
import datetime as dt
import pytz
import json

from requests.auth import HTTPBasicAuth

base_url = "https://sole.cscs.ch:9200"
index_name = ".ds-metrics-facility.telemetry-prealps*"
user = "cscs_user"
passw = "xxxxxxxxxxx"
scroll_time = "1h"


# {{{ scroll_search
def scroll_search(index_name, base_url, timestamp1, timestamp2, user, passw):
    """
    scroll search loops inside ES and is faster than search after
    """
    query = {
        "bool": {
            "must": [
                {"match": {"MessageId": "CrayTelemetry.Power"}},
                {"match": {"Sensor.PhysicalContext": "Rectifier"}},
                {"match": {"Sensor.PhysicalSubContext": "Input"}},
            ],
            "filter": [
                {
                    "range": {
                        "@timestamp": {
                            "format": "strict_date_optional_time",
                            "gte": timestamp1,
                            "lt": timestamp2,
                        }
                    }
                }
            ],
        }
    }
    endpoint = f"{base_url}/{index_name}/_search?scroll=" + str(scroll_time)
    search_params = {
        "size": 10,  # 10000,
        "query": query,
    }

    response = requests.get(
        endpoint, json=search_params, auth=HTTPBasicAuth(user, passw)
    )
    search_results = response.json()
    print(search_results)

    all_hits = search_results["hits"]["hits"]
    if len(all_hits) == 10000:
        scroll_id = search_results.get("_scroll_id")
        # Keep scrolling until there are no more results
        while True:
            scroll_params = {"scroll": scroll_time, "scroll_id": scroll_id}
            scroll_response = requests.get(
                f"{base_url}/_search/scroll",
                json=scroll_params,
                auth=HTTPBasicAuth(user, passw),
            )
            scroll_results = scroll_response.json()
            # print(scroll_results)
            all_hits.extend(scroll_results["hits"]["hits"])
            # continue or stop:
            if len(scroll_results["hits"]["hits"]) == 0:
                break

            # Update the scroll_id for the next scroll request
            scroll_id = scroll_results.get("_scroll_id")

    return all_hits


# }}}


# {{{ weighted_avg
def weighted_avg(x):
    if len(x) > 0:
        L = len(x)
        t = x.index
        v = x.iloc[:]
        total_duration = t[-1] - t[0]
        res = 0
        for i in range(0, L - 1):
            delta = t[i + 1] - t[i]
            res = res + (v[i] * delta)
        res = res / total_duration
        return res
    else:
        return 0


# }}}


# {{{ main
if __name__ == "__main__":
    # ELASTISEARCH TIME UTC TO SUBTRACT 1H TO REGULAR TIME FOR THE 2 TIMESTAMPS
    delta = dt.datetime.now() - dt.datetime.utcnow()
    print(f"delta={delta}")
    timestamp2_ = dt.datetime.now() - delta - dt.timedelta(minutes=5)
    timestamp2 = (timestamp2_).strftime("%Y-%m-%dT%H:%M")
    timestamp1_ = timestamp2_ - dt.timedelta(minutes=1)
    timestamp1 = timestamp1_.strftime("%Y-%m-%dT%H:%M")

    t0 = dt.datetime.now()
    results = scroll_search(index_name, base_url, timestamp1, timestamp2, user,
                            passw)
    t1 = dt.datetime.now()
    print(f"Time scroll api took: {t1 - t0}")

    df_data = pd.json_normalize(results)
    print(len(df_data))
    # print(df_data)
    # print(results)
    # Process the data

    if not (df_data.empty):
        df_dataC = df_data
        df_dataC = df_dataC[
            [
                "_source.@timestamp",
                "_source.Sensor.Index",
                "_source.Sensor.LocationDetail.Cabinet",
                "_source.Sensor.LocationDetail.Chassie",
                "_source.Sensor.Value",
            ]
        ]
        df_dataC["_source.@timestamp"] = pd.to_datetime(
            df_dataC["_source.@timestamp"], format="%Y-%m-%dT%H:%M:%S.%fZ"
        )
        df_dataC = df_dataC.set_index("_source.@timestamp")
        # uncomment to save to csv file:
        # df_dataC.to_csv('data12_4_2024.csv',header=True,index=True)

        j = 0
        cabinet_list = \
            df_dataC["_source.Sensor.LocationDetail.Cabinet"].unique()
        print(cabinet_list)
        L = len(cabinet_list)
        print(L)

        chassis_list = \
            df_dataC["_source.Sensor.LocationDetail.Chassie"].unique()
        print(chassis_list)
        cabinets = {}
        for cab in cabinet_list:
            i = 0
            for ch in chassis_list:
                df0c0 = df_dataC[
                    (df_dataC["_source.Sensor.Index"] == 0) &
                    (df_dataC["_source.Sensor.LocationDetail.Chassie"] == ch) &
                    (df_dataC["_source.Sensor.LocationDetail.Cabinet"] == cab)
                ]
                df1c0 = df_dataC[
                    (df_dataC["_source.Sensor.Index"] == 1) &
                    (df_dataC["_source.Sensor.LocationDetail.Chassie"] == ch) &
                    (df_dataC["_source.Sensor.LocationDetail.Cabinet"] == cab)
                ]
                df2c0 = df_dataC[
                    (df_dataC["_source.Sensor.Index"] == 2) &
                    (df_dataC["_source.Sensor.LocationDetail.Chassie"] == ch) &
                    (df_dataC["_source.Sensor.LocationDetail.Cabinet"] == cab)
                ]
                df3c0 = df_dataC[
                    (df_dataC["_source.Sensor.Index"] == 3) &
                    (df_dataC["_source.Sensor.LocationDetail.Chassie"] == ch) &
                    (df_dataC["_source.Sensor.LocationDetail.Cabinet"] == cab)
                ]
                if i > 0:
                    dfch = (
                        dfch
                        + (weighted_avg(df0c0["_source.Sensor.Value"]))
                        + (weighted_avg(df1c0["_source.Sensor.Value"]))
                        + (weighted_avg(df2c0["_source.Sensor.Value"]))
                        + (weighted_avg(df3c0["_source.Sensor.Value"]))
                    )
                else:
                    dfch = (
                        (weighted_avg(df0c0["_source.Sensor.Value"]))
                        + (weighted_avg(df1c0["_source.Sensor.Value"]))
                        + (weighted_avg(df2c0["_source.Sensor.Value"]))
                        + (weighted_avg(df3c0["_source.Sensor.Value"]))
                    )

                i = i + 1
            cabinet = dfch
            cabinets[cab] = int(round(cabinet))
            j = j + 1
        # print(cabinets)
        timestamp = timestamp2

        result = {
            "quantity": "total cabinet power prealps",
            "message": cabinets,
            "timestamp": (timestamp2_).strftime("%Y-%m-%dT%H:%M"),
            "unit": "Watts",
        }
        print(result)

        message_json = json.dumps(result)
# }}}
